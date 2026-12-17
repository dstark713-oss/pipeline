from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, eye, hstack
from scipy.stats import genpareto

from scripts.global_macro_research.stage3_c4_common import (
    ACCEPTED_TARGET_STATUSES,
    HORIZONS,
    POT_THRESHOLD_QUANTILE,
)

TAIL_ALPHA = 0.05
QR_TAU = 1.0 - TAIL_ALPHA
# Provisional numerical-estimation guards only; not independent-event or OOS pass criteria.
# Their final evaluation role must be frozen explicitly before C4.4.
MIN_QR_TRAIN_ROWS = 100
MIN_POT_EXCEEDANCES = 30
FEATURE_COLUMNS = (
    "log_rv5_rv20",
    "downside_share_rv20",
    "latest_negative_standardized",
)


def _finite_segment_history(series, source_close_date) -> np.ndarray:
    """Return only the current finite return segment available at the source close."""
    dates = np.asarray(series.dates)
    cutoff = np.datetime64(pd.Timestamp(source_close_date).date(), "D")
    end = int(np.searchsorted(dates, cutoff, side="right") - 1)
    if end < 0:
        return np.asarray([], dtype=float)
    values = np.asarray(series.returns, dtype=float)
    segment_ids = np.asarray(series.segments)
    if not np.isfinite(values[end]):
        return np.asarray([], dtype=float)
    segment_id = segment_ids[end]
    indices = np.flatnonzero(
        (segment_ids[: end + 1] == segment_id) & np.isfinite(values[: end + 1])
    )
    if not len(indices):
        return np.asarray([], dtype=float)
    # A finite return gap inside one segment is not silently bridged.
    last = int(indices[-1])
    start = last
    while start > 0 and segment_ids[start - 1] == segment_id and np.isfinite(values[start - 1]):
        start -= 1
    return values[start : last + 1]


def own_history_features(
    returns: np.ndarray,
    ewma_daily_variance: float,
) -> dict[str, float]:
    """The three frozen own-history predictors, using only returns before decision time."""
    values = np.asarray(returns, dtype=float)
    missing = {name: np.nan for name in FEATURE_COLUMNS}
    if len(values) < 20 or not np.isfinite(values[-20:]).all():
        return missing
    recent = values[-20:]
    rv20 = float(np.sum(np.square(recent)))
    rv5 = float(np.sum(np.square(recent[-5:])))
    if rv20 <= 0 or rv5 <= 0:
        return missing
    daily_scale = float(np.sqrt(ewma_daily_variance))
    if not np.isfinite(daily_scale) or daily_scale <= 0:
        return missing
    return {
        "log_rv5_rv20": float(np.log(rv5 / rv20)),
        "downside_share_rv20": float(np.sum(np.square(recent[recent < 0])) / rv20),
        "latest_negative_standardized": float(min(float(recent[-1]), 0.0) / daily_scale),
    }


def build_c4_feature_panel(panel: pd.DataFrame, series: dict) -> pd.DataFrame:
    """Attach frozen causal predictors to each C4 origin without using future returns."""
    result = panel.copy()
    for column in FEATURE_COLUMNS:
        result[column] = np.nan
    for iid, rows in result.groupby("instrument_id", sort=False):
        instrument = series[iid]
        for index, row in rows.iterrows():
            if pd.isna(row["source_close_date"]):
                continue
            variance = row.get("ewma_daily_variance_h5", np.nan)
            if not np.isfinite(variance) or variance <= 0:
                continue
            history = _finite_segment_history(instrument, row["source_close_date"])
            features = own_history_features(history, float(variance))
            for column, value in features.items():
                result.at[index, column] = value
    return result


def _training_rows(
    panel: pd.DataFrame,
    instrument_id: str,
    horizon: int,
    fold_start,
) -> pd.DataFrame:
    status_col = f"target_status_h{horizon}"
    end_col = f"target_end_close_date_h{horizon}"
    scale_col = f"ewma_scale_h{horizon}"
    loss_col = f"standardized_loss_h{horizon}"
    rows = panel.loc[
        panel["instrument_id"].eq(instrument_id)
        & (panel["decision_date"] < pd.Timestamp(fold_start))
        & panel[status_col].isin(ACCEPTED_TARGET_STATUSES)
        & panel[end_col].notna()
        & (panel[end_col] < pd.Timestamp(fold_start))
        & np.isfinite(panel[loss_col])
        & np.isfinite(panel[scale_col])
        & (panel[scale_col] > 0)
    ].copy()
    rows = rows.loc[np.isfinite(rows[list(FEATURE_COLUMNS)]).all(axis=1)]
    return rows.sort_values("decision_date").reset_index(drop=True)


def fit_quantile_regression(
    train: pd.DataFrame,
    *,
    tau: float = QR_TAU,
    min_train_rows: int = MIN_QR_TRAIN_ROWS,
) -> dict[str, Any]:
    """Fit linear 95th-percentile regression by its exact quantile-loss LP."""
    if not 0.0 < tau < 1.0:
        raise ValueError("tau must be strictly between zero and one")
    required = list(FEATURE_COLUMNS) + ["standardized_loss"]
    if any(column not in train for column in required):
        raise KeyError("QR training frame is missing frozen features or standardized_loss")
    clean = train.loc[
        np.isfinite(train[required]).all(axis=1)
    ].copy()
    n = len(clean)
    if n < min_train_rows:
        return {
            "status": "INSUFFICIENT_TRAIN_ROWS",
            "n_train": int(n),
            "minimum_train_rows": int(min_train_rows),
        }

    x_raw = clean[list(FEATURE_COLUMNS)].to_numpy(dtype=float)
    y = clean["standardized_loss"].to_numpy(dtype=float)
    means = x_raw.mean(axis=0)
    scales = x_raw.std(axis=0, ddof=0)
    scales = np.where(scales > 1e-12, scales, 1.0)
    x = np.column_stack([np.ones(n), (x_raw - means) / scales])
    p = x.shape[1]

    # Variables are [beta(p), positive residual(n), negative residual(n)].
    objective = np.r_[np.zeros(p), np.full(n, tau), np.full(n, 1.0 - tau)]
    equality = hstack(
        [csr_matrix(x), eye(n, format="csr"), -eye(n, format="csr")],
        format="csc",
    )
    bounds = [(None, None)] * p + [(0.0, None)] * (2 * n)
    result = linprog(
        objective,
        A_eq=equality,
        b_eq=y,
        bounds=bounds,
        method="highs",
    )
    if not result.success or result.x is None or not np.isfinite(result.fun):
        return {
            "status": "QR_OPTIMIZATION_FAILED",
            "optimizer_message": str(result.message),
            "n_train": int(n),
        }
    coefficients = np.asarray(result.x[:p], dtype=float)
    if not np.isfinite(coefficients).all():
        return {"status": "QR_NONFINITE_COEFFICIENTS", "n_train": int(n)}
    return {
        "status": "OK",
        "tau": float(tau),
        "n_train": int(n),
        "feature_columns": list(FEATURE_COLUMNS),
        "feature_means": means.tolist(),
        "feature_scales": scales.tolist(),
        "coefficients": coefficients.tolist(),
        "objective": float(result.fun),
        "solver": "scipy.optimize.linprog(method=highs)",
    }


def predict_quantile_regression(
    fit: dict[str, Any],
    features: dict[str, float],
    ewma_horizon_scale: float,
) -> dict[str, Any]:
    """Convert the fitted standardized-loss quantile to lower-return VaR."""
    if fit.get("status") != "OK":
        return {
            "status": fit.get("status", "QR_UNAVAILABLE"),
            "var_lower": np.nan,
            "es_lower": np.nan,
            "es_status": "NOT_ESTIMATED_BY_QR",
        }
    vector = np.asarray([features.get(name, np.nan) for name in FEATURE_COLUMNS], dtype=float)
    scale = float(ewma_horizon_scale)
    if not np.isfinite(vector).all() or not np.isfinite(scale) or scale <= 0:
        return {
            "status": "MISSING_ORIGIN_FEATURES",
            "var_lower": np.nan,
            "es_lower": np.nan,
            "es_status": "NOT_ESTIMATED_BY_QR",
        }
    means = np.asarray(fit["feature_means"], dtype=float)
    scales = np.asarray(fit["feature_scales"], dtype=float)
    coefficients = np.asarray(fit["coefficients"], dtype=float)
    standardized = (vector - means) / scales
    predicted_loss_quantile = float(coefficients[0] + np.dot(coefficients[1:], standardized))
    if not np.isfinite(predicted_loss_quantile):
        return {
            "status": "QR_NONFINITE_FORECAST",
            "var_lower": np.nan,
            "es_lower": np.nan,
            "es_status": "NOT_ESTIMATED_BY_QR",
        }
    return {
        "status": "OK",
        "var_lower": float(-scale * predicted_loss_quantile),
        "es_lower": np.nan,
        "es_status": "NOT_ESTIMATED_BY_QR",
        "predicted_standardized_loss_q95": predicted_loss_quantile,
        "forecast_scale": scale,
    }


def fit_pot_gpd(
    train: pd.DataFrame,
    *,
    threshold_quantile: float = POT_THRESHOLD_QUANTILE,
    alpha: float = TAIL_ALPHA,
    min_exceedances: int = MIN_POT_EXCEEDANCES,
) -> dict[str, Any]:
    """Fit a train-only GPD to standardized-loss exceedances over the fixed 90% threshold."""
    if not np.isclose(threshold_quantile, POT_THRESHOLD_QUANTILE):
        raise ValueError("C4 POT threshold quantile is frozen at 0.90")
    if not 0.0 < alpha < 0.5:
        raise ValueError("alpha must be between zero and 0.5")
    if "standardized_loss" not in train:
        raise KeyError("POT training frame is missing standardized_loss")
    losses = train["standardized_loss"].to_numpy(dtype=float)
    losses = losses[np.isfinite(losses)]
    if len(losses) < max(min_exceedances * 3, 60):
        return {
            "status": "INSUFFICIENT_TRAIN_ROWS",
            "n_train": int(len(losses)),
            "minimum_train_rows": int(max(min_exceedances * 3, 60)),
        }
    threshold = float(np.quantile(losses, threshold_quantile, method="linear"))
    exceedances = losses[losses > threshold] - threshold
    p_u = float(len(exceedances) / len(losses))
    if len(exceedances) < min_exceedances:
        return {
            "status": "INSUFFICIENT_EXCEEDANCES",
            "n_train": int(len(losses)),
            "threshold_u": threshold,
            "n_exceedances": int(len(exceedances)),
            "p_u": p_u,
            "threshold_quantile": float(threshold_quantile),
            "minimum_exceedances": int(min_exceedances),
        }
    if p_u <= alpha:
        return {
            "status": "THRESHOLD_TAIL_DOES_NOT_REACH_ALPHA",
            "n_train": int(len(losses)),
            "threshold_u": threshold,
            "n_exceedances": int(len(exceedances)),
            "p_u": p_u,
        }
    try:
        shape, location, scale = genpareto.fit(exceedances, floc=0.0)
    except Exception as exc:
        return {
            "status": "GPD_OPTIMIZATION_FAILED",
            "optimizer_message": str(exc),
            "n_train": int(len(losses)),
            "threshold_u": threshold,
            "n_exceedances": int(len(exceedances)),
            "p_u": p_u,
        }
    shape, location, scale = float(shape), float(location), float(scale)
    if (
        not np.isfinite([shape, location, scale]).all()
        or abs(location) > 1e-8
        or scale <= 0
    ):
        return {
            "status": "GPD_INVALID_PARAMETERS",
            "n_train": int(len(losses)),
            "threshold_u": threshold,
            "n_exceedances": int(len(exceedances)),
            "p_u": p_u,
            "xi": shape,
            "beta": scale,
        }

    ratio = p_u / alpha
    if abs(shape) < 1e-8:
        loss_quantile = threshold + scale * np.log(ratio)
    else:
        loss_quantile = threshold + (scale / shape) * (ratio**shape - 1.0)
    support = 1.0 + shape * (loss_quantile - threshold) / scale
    if (
        not np.isfinite(loss_quantile)
        or loss_quantile < threshold
        or not np.isfinite(support)
        or support <= 0
    ):
        return {
            "status": "GPD_QUANTILE_OUTSIDE_SUPPORT",
            "n_train": int(len(losses)),
            "threshold_u": threshold,
            "n_exceedances": int(len(exceedances)),
            "p_u": p_u,
            "xi": shape,
            "beta": scale,
        }

    es_loss = np.nan
    es_status = "INFINITE_ES" if shape >= 1.0 else "OK"
    if shape < 1.0:
        es_loss = float((loss_quantile + scale - shape * threshold) / (1.0 - shape))
        if not np.isfinite(es_loss) or es_loss < loss_quantile:
            es_loss = np.nan
            es_status = "ES_NUMERICALLY_INVALID"

    return {
        "status": "OK",
        "n_train": int(len(losses)),
        "n_exceedances": int(len(exceedances)),
        "p_u": p_u,
        "threshold_quantile": float(threshold_quantile),
        "threshold_u": threshold,
        "xi": shape,
        "beta": scale,
        "loss_var_05_standardized": float(loss_quantile),
        "loss_es_05_standardized": es_loss,
        "es_status": es_status,
        "optimizer": "scipy.stats.genpareto.fit(method=MLE, floc=0)",
    }


def predict_pot_gpd(
    fit: dict[str, Any],
    ewma_horizon_scale: float,
) -> dict[str, Any]:
    """Transform the fitted standardized-loss POT quantiles into lower-return VaR/ES."""
    if fit.get("status") != "OK":
        return {
            "status": fit.get("status", "POT_UNAVAILABLE"),
            "var_lower": np.nan,
            "es_lower": np.nan,
            "es_status": fit.get("es_status", "UNAVAILABLE"),
        }
    scale = float(ewma_horizon_scale)
    if not np.isfinite(scale) or scale <= 0:
        return {
            "status": "INVALID_ORIGIN_SCALE",
            "var_lower": np.nan,
            "es_lower": np.nan,
            "es_status": "UNAVAILABLE",
        }
    var_lower = -scale * float(fit["loss_var_05_standardized"])
    es_loss = fit.get("loss_es_05_standardized", np.nan)
    es_lower = -scale * float(es_loss) if np.isfinite(es_loss) else np.nan
    return {
        "status": "OK",
        "var_lower": float(var_lower),
        "es_lower": float(es_lower) if np.isfinite(es_lower) else np.nan,
        "es_status": fit.get("es_status", "UNAVAILABLE"),
        "forecast_scale": scale,
        "threshold_u": float(fit["threshold_u"]),
        "threshold_quantile": float(fit["threshold_quantile"]),
        "p_u": float(fit["p_u"]),
        "xi": float(fit["xi"]),
        "beta": float(fit["beta"]),
        "n_train": int(fit["n_train"]),
        "n_exceedances": int(fit["n_exceedances"]),
    }


def fit_origin_models(
    panel: pd.DataFrame,
    instrument_id: str,
    fold_start,
) -> dict[int, dict[str, dict[str, Any]]]:
    """Fit QR and POT once per instrument/horizon/monthly fold, using target-end purge."""
    fitted: dict[int, dict[str, dict[str, Any]]] = {}
    for horizon in HORIZONS:
        train = _training_rows(panel, instrument_id, horizon, fold_start).rename(
            columns={f"standardized_loss_h{horizon}": "standardized_loss"}
        )
        fitted[horizon] = {
            "QUANTILE_REGRESSION": fit_quantile_regression(train),
            "POT_GPD": fit_pot_gpd(train),
        }
    return fitted


def forecast_origin_models(
    panel: pd.DataFrame,
    instrument_id: str,
    decision_date,
    fitted: dict[int, dict[str, dict[str, Any]]],
    *,
    origin_values: dict[str, Any] | None = None,
) -> list[dict]:
    """Produce the two C4.3 forecasts for one instrument and decision date."""
    if origin_values is None:
        origin = panel.loc[
            panel["instrument_id"].eq(instrument_id)
            & (panel["decision_date"] == pd.Timestamp(decision_date))
        ]
        if len(origin) != 1:
            raise ValueError("C4 origin must resolve to exactly one instrument/date row")
        row = origin.iloc[0]
    else:
        if (
            origin_values.get("instrument_id") != instrument_id
            or pd.Timestamp(origin_values.get("decision_date")) != pd.Timestamp(decision_date)
        ):
            raise ValueError("provided C4 origin row does not match instrument/date")
        row = origin_values
    features = {name: float(row[name]) for name in FEATURE_COLUMNS}
    outputs: list[dict] = []
    for horizon in HORIZONS:
        scale = float(row.get(f"ewma_scale_h{horizon}", np.nan))
        qr_fit = fitted[horizon]["QUANTILE_REGRESSION"]
        qr_forecast = predict_quantile_regression(qr_fit, features, scale)
        qr_forecast.update({
            "fit_n_train": qr_fit.get("n_train"),
            "fit_objective": qr_fit.get("objective"),
            "fit_solver": qr_fit.get("solver"),
            "fit_coefficients": qr_fit.get("coefficients"),
            "fit_feature_means": qr_fit.get("feature_means"),
            "fit_feature_scales": qr_fit.get("feature_scales"),
        })
        pot_forecast = predict_pot_gpd(fitted[horizon]["POT_GPD"], scale)
        for model_id, forecast in (
            ("QUANTILE_REGRESSION", qr_forecast),
            ("POT_GPD", pot_forecast),
        ):
            outputs.append({
                "decision_date": pd.Timestamp(decision_date),
                "instrument_id": instrument_id,
                "horizon": int(horizon),
                "model": model_id,
                **forecast,
            })
    return outputs
