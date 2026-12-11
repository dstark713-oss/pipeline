from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.signal import lfilter
from sklearn.linear_model import LinearRegression

from .data import ASSET_IDS, DEFAULT_DB, DEFAULT_DECISION_DB, HORIZONS
from .h3b_data import EPSILON, HAR_WINDOWS, ACCEPTED_TARGET_STATUSES, load_h3b_inputs

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "h3_b_volatility"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h3_b_volatility_report.md"
EWMA_LAMBDA = 0.94
MIN_TRAIN_YEARS = 3
MIN_TRAIN_ROWS = 500
ROLLING_YEARS = 5
BOOTSTRAP_REPETITIONS = 300
BOOTSTRAP_BLOCK_DATES = 40
SEED = 29


def _finite_segments(values: np.ndarray) -> list[np.ndarray]:
    valid = np.isfinite(values)
    edges = np.diff(np.r_[False, valid, False].astype(int))
    starts, ends = np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)
    return [values[a:b].astype(float) for a, b in zip(starts, ends) if b > a]


def _garch_filter(
    returns: np.ndarray, omega: float, alpha: float, beta: float, initial_variance: float
) -> np.ndarray:
    """Conditional variance h_t aligned with r_t; initial h_0 is common pooled variance."""
    r = np.asarray(returns, dtype=float)
    if not len(r):
        return np.asarray([], dtype=float)
    squared = np.square(r)
    x = np.empty(len(r), dtype=float)
    x[0] = initial_variance
    if len(r) > 1:
        x[1:] = omega + alpha * squared[:-1]
    return lfilter([1.0], [1.0, -beta], x)


def _fit_pooled_garch(
    series: dict, cutoff: pd.Timestamp, rolling_years: int | None
) -> dict:
    """One GARCH(1,1): one omega/alpha/beta and one pooled initial variance for all assets."""
    cutoff64 = np.datetime64(cutoff.date(), "D")
    lower64 = (
        np.datetime64((cutoff - pd.DateOffset(years=rolling_years)).date(), "D")
        if rolling_years is not None else None
    )
    samples: dict[str, list[np.ndarray]] = {}
    all_values = []
    segment_rows: list[np.ndarray] = []
    segment_assets: list[int] = []
    for asset_index, iid in enumerate(ASSET_IDS):
        s = series[iid]
        mask = s.dates < cutoff64
        if lower64 is not None:
            mask &= s.dates >= lower64
        segments = _finite_segments(s.returns[mask])
        samples[iid] = segments
        for segment in segments:
            if len(segment) >= 2:
                segment_rows.append(segment)
                segment_assets.append(asset_index)
        all_values.extend(seg for seg in segments if len(seg))
    if not all_values:
        return {"status": "NO_TRAIN_RETURNS"}
    pooled = np.concatenate(all_values)
    if len(pooled) < 100 or not np.isfinite(pooled).all():
        return {"status": "INSUFFICIENT_TRAIN_RETURNS", "n_returns": int(len(pooled))}

    # Keep instrument sequences independent, but evaluate them in one vectorized
    # lfilter call per likelihood evaluation.
    asset_variances = [
        float(np.mean(np.square(np.concatenate(samples[iid]))))
        for iid in ASSET_IDS if samples[iid]
    ]
    initial_variance = max(float(np.mean(asset_variances)), 1e-12)
    scale = initial_variance
    max_length = max(map(len, segment_rows))
    returns_matrix = np.zeros((len(segment_rows), max_length), dtype=float)
    valid_matrix = np.zeros((len(segment_rows), max_length), dtype=bool)
    for row_index, segment in enumerate(segment_rows):
        returns_matrix[row_index, :len(segment)] = segment
        valid_matrix[row_index, :len(segment)] = True
    squared = np.square(returns_matrix)
    asset_codes = np.asarray(segment_assets, dtype=int)
    observation_mask = valid_matrix[:, 1:]
    observation_counts = np.bincount(
        asset_codes, weights=observation_mask.sum(axis=1), minlength=len(ASSET_IDS)
    )
    active_assets = observation_counts > 0

    def objective(params: np.ndarray) -> tuple[float, np.ndarray]:
        omega, alpha, beta = map(float, params)
        innovations = np.empty_like(returns_matrix)
        innovations[:, 0] = initial_variance
        innovations[:, 1:] = omega + alpha * squared[:, :-1]
        variance_full = lfilter([1.0], [1.0, -beta], innovations, axis=1)
        variance = np.maximum(variance_full[:, 1:], 1e-12)
        actual_sq = squared[:, 1:]
        losses = np.log(variance) + actual_sq / variance
        segment_sums = np.sum(np.where(observation_mask, losses, 0.0), axis=1)
        asset_sums = np.bincount(asset_codes, weights=segment_sums, minlength=len(ASSET_IDS))
        asset_means = asset_sums[active_assets] / observation_counts[active_assets]
        value = float(np.mean(asset_means)) if len(asset_means) else 1e12

        # Exact gradient of Gaussian quasi-likelihood through the GARCH recursion.
        d_omega_input = np.zeros_like(innovations)
        d_omega_input[:, 1:] = 1.0
        d_alpha_input = np.zeros_like(innovations)
        d_alpha_input[:, 1:] = squared[:, :-1]
        d_beta_input = np.zeros_like(innovations)
        d_beta_input[:, 1:] = variance_full[:, :-1]
        derivatives = (
            lfilter([1.0], [1.0, -beta], d_omega_input, axis=1)[:, 1:],
            lfilter([1.0], [1.0, -beta], d_alpha_input, axis=1)[:, 1:],
            lfilter([1.0], [1.0, -beta], d_beta_input, axis=1)[:, 1:],
        )
        loss_gradient = (1.0 / variance) - (actual_sq / np.square(variance))
        gradient = []
        for derivative in derivatives:
            segment_gradient = np.sum(
                np.where(observation_mask, loss_gradient * derivative, 0.0), axis=1
            )
            asset_gradient = np.bincount(
                asset_codes, weights=segment_gradient, minlength=len(ASSET_IDS)
            )
            gradient.append(float(np.mean(
                asset_gradient[active_assets] / observation_counts[active_assets]
            )))
        return value, np.asarray(gradient, dtype=float)

    x0 = np.asarray([max(scale * 0.05, 1e-12), 0.05, 0.90])
    bounds = [
        (max(scale * 1e-8, 1e-14), max(scale * 2.0, 1e-10)),
        (1e-6, 0.5),
        (1e-6, 0.998),
    ]
    result = minimize(
        objective, x0, method="SLSQP", jac=True, bounds=bounds,
        constraints=[{"type": "ineq", "fun": lambda p: 0.999 - p[1] - p[2]}],
        options={"maxiter": 250, "ftol": 1e-9},
    )
    if not result.success or not np.isfinite(result.fun):
        return {
            "status": "GARCH_OPTIMIZATION_FAILED",
            "optimizer_message": str(result.message),
            "n_returns": int(len(pooled)),
            "initial_variance": initial_variance,
        }
    omega, alpha, beta = map(float, result.x)
    return {
        "status": "OK", "omega": omega, "alpha": alpha, "beta": beta,
        "initial_variance": initial_variance, "n_returns": int(len(pooled)),
        "n_instruments": int(sum(bool(samples[iid]) for iid in ASSET_IDS)),
        "objective": float(result.fun), "iterations": int(result.nit),
        "parameterization": "single_global_omega_alpha_beta_no_instrument_parameters",
    }


def _history_for_forecast(s, source_close_date: pd.Timestamp, rolling_years: int | None) -> np.ndarray:
    source64 = np.datetime64(source_close_date.date(), "D")
    mask = s.dates <= source64
    if rolling_years is not None:
        lower = np.datetime64((source_close_date - pd.DateOffset(years=rolling_years)).date(), "D")
        mask &= s.dates >= lower
    return s.returns[mask]


def _garch_forecast(
    returns: np.ndarray, params: dict, horizon: int
) -> tuple[float, str]:
    segments = _finite_segments(returns)
    if not segments:
        return np.nan, "NO_VALID_RETURN_HISTORY"
    last_segment = segments[-1]
    omega, alpha, beta = params["omega"], params["alpha"], params["beta"]
    h = _garch_filter(last_segment, omega, alpha, beta, params["initial_variance"])
    if not len(h):
        return np.nan, "NO_VALID_RETURN_HISTORY"
    next_variance = omega + alpha * last_segment[-1] ** 2 + beta * h[-1]
    forecasts = []
    value = max(float(next_variance), 1e-12)
    for step in range(horizon):
        forecasts.append(value)
        value = omega + (alpha + beta) * value
    return float(np.sum(forecasts)), "OK"


def _ewma_forecast(
    returns: np.ndarray, initial_variance: float, horizon: int, decay: float = EWMA_LAMBDA
) -> tuple[float, str]:
    segments = _finite_segments(returns)
    if not segments:
        return np.nan, "NO_VALID_RETURN_HISTORY"
    last_segment = segments[-1]
    if not len(last_segment):
        return np.nan, "NO_VALID_RETURN_HISTORY"
    x = np.square(last_segment)
    variance_path = lfilter(
        [1.0 - decay], [1.0, -decay], x,
        zi=[decay * max(initial_variance, 1e-12)],
    )[0]
    # The final filtered value already includes the last observed return.
    next_variance = float(variance_path[-1])
    return float(horizon * max(next_variance, 1e-12)), "OK"


def _har_design(frame: pd.DataFrame) -> np.ndarray:
    numeric = np.column_stack([
        np.log(np.maximum(frame[f"rv_past_{w}"].to_numpy(float), EPSILON))
        for w in HAR_WINDOWS
    ])
    categories = np.column_stack([
        frame["instrument_id"].eq(iid).to_numpy(float) for iid in ASSET_IDS[1:]
    ])
    return np.column_stack([numeric, categories])


def _fit_har(train: pd.DataFrame) -> dict:
    x = _har_design(train)
    y = np.log(np.maximum(train["target"].to_numpy(float), EPSILON))
    counts = train.groupby("instrument_id")["instrument_id"].transform("count").to_numpy(float)
    weights = 1.0 / counts
    weights = weights / weights.mean()
    model = LinearRegression()
    model.fit(x, y, sample_weight=weights)
    residual = y - model.predict(x)
    smearing = float(np.average(np.exp(np.clip(residual, -50, 50)), weights=weights))
    return {"model": model, "smearing": max(smearing, EPSILON)}


def _har_predict(model: dict, test: pd.DataFrame) -> np.ndarray:
    log_prediction = model["model"].predict(_har_design(test))
    return np.maximum(np.exp(np.clip(log_prediction, -50, 50)) * model["smearing"], EPSILON)


def _qlike(actual: np.ndarray, forecast: np.ndarray) -> np.ndarray:
    y = np.maximum(np.asarray(actual, dtype=float), 0.0)
    f = np.maximum(np.asarray(forecast, dtype=float), EPSILON)
    ratio = np.maximum(y / f, EPSILON)
    return ratio - np.log(ratio) - 1.0


def _metric_values(frame: pd.DataFrame) -> dict:
    y = frame["actual_rv"].to_numpy(float)
    p = frame["forecast_rv"].to_numpy(float)
    valid = np.isfinite(y) & np.isfinite(p) & (p > 0)
    y, p = y[valid], p[valid]
    if not len(y):
        return {"n": 0, "qlike": np.nan, "mae": np.nan, "rmse": np.nan, "mean_forecast_realized_ratio": np.nan}
    return {
        "n": int(len(y)),
        "qlike": float(np.mean(_qlike(y, p))),
        "mae": float(np.mean(np.abs(p - y))),
        "rmse": float(np.sqrt(np.mean(np.square(p - y)))),
        "mean_forecast_realized_ratio": float(np.mean(p / np.maximum(y, EPSILON))),
    }


def _bootstrap_date_indices(n_dates: int, repetitions: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    offsets = np.arange(BOOTSTRAP_BLOCK_DATES)
    blocks = int(np.ceil(n_dates / BOOTSTRAP_BLOCK_DATES))
    starts = rng.integers(0, n_dates, size=(repetitions, blocks))
    return ((starts[:, :, None] + offsets[None, None, :]) % n_dates).reshape(
        repetitions, -1
    )[:, :n_dates]


def _block_ci(frame: pd.DataFrame, repetitions: int = BOOTSTRAP_REPETITIONS, seed: int = SEED) -> dict:
    valid = frame.loc[
        np.isfinite(frame["actual_rv"]) & np.isfinite(frame["forecast_rv"])
        & (frame["forecast_rv"] > 0),
        ["decision_date", "actual_rv", "forecast_rv"],
    ].copy()
    if valid.empty:
        return {key: (np.nan, np.nan) for key in ("qlike", "mae", "rmse")}
    valid = valid.sort_values("decision_date")
    codes, dates = pd.factorize(valid["decision_date"], sort=True)
    n_dates = len(dates)
    if n_dates < 2 * BOOTSTRAP_BLOCK_DATES:
        return {key: (np.nan, np.nan) for key in ("qlike", "mae", "rmse")}

    actual = valid["actual_rv"].to_numpy(float)
    forecast = valid["forecast_rv"].to_numpy(float)
    counts = np.bincount(codes, minlength=n_dates).astype(float)
    qlike_sum = np.bincount(codes, weights=_qlike(actual, forecast), minlength=n_dates)
    abs_sum = np.bincount(codes, weights=np.abs(forecast - actual), minlength=n_dates)
    sq_sum = np.bincount(codes, weights=np.square(forecast - actual), minlength=n_dates)
    sampled = _bootstrap_date_indices(n_dates, repetitions, seed)
    denominator = counts[sampled].sum(axis=1)
    values = {
        "qlike": qlike_sum[sampled].sum(axis=1) / denominator,
        "mae": abs_sum[sampled].sum(axis=1) / denominator,
        "rmse": np.sqrt(sq_sum[sampled].sum(axis=1) / denominator),
    }
    return {
        key: tuple(np.quantile(value, [0.025, 0.975]).astype(float))
        for key, value in values.items()
    }


def _paired_block_comparison(
    predictions: pd.DataFrame, horizon: int, model_a: str, model_b: str,
    repetitions: int = BOOTSTRAP_REPETITIONS, seed: int = SEED,
) -> dict:
    subset = predictions.loc[predictions["horizon"].eq(horizon)]
    a = subset.loc[subset["model"].eq(model_a), ["decision_date", "instrument_id", "actual_rv", "forecast_rv"]]
    b = subset.loc[subset["model"].eq(model_b), ["decision_date", "instrument_id", "forecast_rv"]]
    paired = a.merge(b, on=["decision_date", "instrument_id"], suffixes=("_a", "_b"), validate="one_to_one")
    paired = paired.loc[
        np.isfinite(paired["actual_rv"]) & np.isfinite(paired["forecast_rv_a"])
        & np.isfinite(paired["forecast_rv_b"])
    ].copy()
    if paired.empty:
        return {"n": 0, "mean_delta_qlike_a_minus_b": np.nan, "ci95_low": np.nan, "ci95_high": np.nan, "p_value": np.nan}
    paired["loss_delta"] = _qlike(paired["actual_rv"].to_numpy(), paired["forecast_rv_a"].to_numpy()) - _qlike(
        paired["actual_rv"].to_numpy(), paired["forecast_rv_b"].to_numpy()
    )
    paired = paired.sort_values("decision_date")
    codes, dates = pd.factorize(paired["decision_date"], sort=True)
    if len(dates) < 2 * BOOTSTRAP_BLOCK_DATES:
        return {"n": len(paired), "mean_delta_qlike_a_minus_b": float(paired.loss_delta.mean()),
                "ci95_low": np.nan, "ci95_high": np.nan, "p_value": np.nan}
    delta_sums = np.bincount(
        codes, weights=paired["loss_delta"].to_numpy(float), minlength=len(dates)
    )
    counts = np.bincount(codes, minlength=len(dates)).astype(float)
    sampled = _bootstrap_date_indices(
        len(dates), repetitions, seed + horizon + len(model_a) + len(model_b)
    )
    samples_array = delta_sums[sampled].sum(axis=1) / counts[sampled].sum(axis=1)
    low, high = np.quantile(samples_array, [0.025, 0.975])
    observed = float(paired["loss_delta"].mean())
    centered_null = samples_array - observed
    p_value = min(1.0, (
        np.count_nonzero(np.abs(centered_null) >= abs(observed)) + 1
    ) / (repetitions + 1))
    return {
        "n": int(len(paired)), "mean_delta_qlike_a_minus_b": observed,
        "ci95_low": float(low), "ci95_high": float(high), "p_value": float(p_value),
    }


def _holm(values: list[float], family_size: int = 4) -> list[float]:
    arr = np.asarray(values, dtype=float)
    out = np.full(len(arr), np.nan)
    valid = np.flatnonzero(np.isfinite(arr))
    if not len(valid):
        return out.tolist()
    order = valid[np.argsort(arr[valid])]
    adjusted = np.maximum.accumulate([(max(family_size, len(valid)) - i) * arr[idx] for i, idx in enumerate(order)])
    for idx, value in zip(order, adjusted):
        out[idx] = min(1.0, float(value))
    return out.tolist()


def _pit_state_metrics(panel: pd.DataFrame, predictions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for horizon in HORIZONS:
        rv_col = f"rv_past_{min(horizon, 20)}"
        states = []
        eligible = panel.loc[panel.feature_status.eq("OK"), ["decision_date", "instrument_id", rv_col]].copy()
        for iid, group in eligible.sort_values("decision_date").groupby("instrument_id"):
            values = group[rv_col].astype(float)
            low = values.rolling(756, min_periods=252).quantile(1 / 3).shift(1)
            high = values.rolling(756, min_periods=252).quantile(2 / 3).shift(1)
            labels = np.where(values < low, "LOW", np.where(values > high, "HIGH", "MID"))
            state = group[["decision_date", "instrument_id"]].copy()
            state["pit_state"] = labels
            state.loc[low.isna() | high.isna(), "pit_state"] = "INSUFFICIENT_PIT_HISTORY"
            states.append(state)
        state_frame = pd.concat(states, ignore_index=True)
        p = predictions.loc[predictions.horizon.eq(horizon)].merge(
            state_frame, on=["decision_date", "instrument_id"], how="left", validate="many_to_one"
        )
        for (model, state), group in p.groupby(["model", "pit_state"]):
            if state == "INSUFFICIENT_PIT_HISTORY" or len(group) < 30:
                continue
            rows.append({"horizon": horizon, "model": model, "pit_state": state, **_metric_values(group)})
    return pd.DataFrame(rows)


def run_experiment(
    input_db: Path = DEFAULT_DB, decision_panel_db: Path = DEFAULT_DECISION_DB,
    output_dir: Path = DEFAULT_OUT, min_train_years: int = MIN_TRAIN_YEARS,
    rolling_years: int = ROLLING_YEARS, bootstrap_repetitions: int = BOOTSTRAP_REPETITIONS,
) -> dict:
    run_started = time.perf_counter()
    print("[H3-B] Loading SQLite inputs and building the PIT panel...", flush=True)
    metadata, series, decision_dates, panel = load_h3b_inputs(input_db, decision_panel_db)
    print(
        f"[H3-B] Panel ready: {len(panel):,} rows in {time.perf_counter() - run_started:.1f}s",
        flush=True,
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    panel.to_csv(output_dir / "feature_target_panel.csv", index=False)

    predictions_all = []
    fold_rows = []
    garch_parameter_rows = []
    coverage_rows = []
    garch_fit_cache: dict[tuple[str, str], dict] = {}

    for horizon in HORIZONS:
        status_col = f"target_status_h{horizon}"
        end_col = f"target_end_close_date_h{horizon}"
        frame = panel.loc[
            panel.feature_status.eq("OK")
            & panel[status_col].isin(ACCEPTED_TARGET_STATUSES)
            & panel[f"rv_future_{horizon}"].notna()
        ].copy()
        frame["target"] = frame[f"rv_future_{horizon}"].astype(float)
        frame["target_end_close_date"] = pd.to_datetime(frame[end_col])
        first_dates = frame.groupby("instrument_id").decision_date.min()
        if len(first_dates) != len(ASSET_IDS):
            raise RuntimeError(f"H{horizon}: at least one instrument has no valid examples")
        first_oos = max(first_dates) + pd.DateOffset(years=min_train_years)
        first_month = first_oos.to_period("M").start_time
        last_month = frame.decision_date.max().to_period("M")
        months = pd.period_range(first_month.to_period("M"), last_month, freq="M")

        for month in months:
            test_start = month.start_time
            test_end = (month + 1).start_time
            test = frame.loc[
                frame.decision_date.ge(test_start) & frame.decision_date.lt(test_end)
            ].copy()
            train = frame.loc[
                frame.decision_date.lt(test_start)
                & frame.target_end_close_date.lt(test_start)
            ].copy()
            if len(train) < MIN_TRAIN_ROWS or test.empty:
                fold_rows.append({
                    "horizon": horizon, "wf_scheme": "expanding", "fold_month": str(month),
                    "train_rows": len(train), "test_rows": len(test),
                    "fold_status": "SKIPPED_INSUFFICIENT_TRAIN_OR_TEST",
                })
                continue

            for wf_scheme, rolling in (("expanding", None), ("rolling_5y", rolling_years)):
                if rolling is None:
                    har_train = train
                else:
                    lower = test_start - pd.DateOffset(years=rolling)
                    har_train = train.loc[train.decision_date.ge(lower)].copy()
                if len(har_train) < MIN_TRAIN_ROWS:
                    fold_rows.append({
                        "horizon": horizon, "wf_scheme": wf_scheme, "fold_month": str(month),
                        "train_rows": len(har_train), "test_rows": len(test),
                        "fold_status": "SKIPPED_INSUFFICIENT_TRAIN_OR_TEST",
                    })
                    continue

                # Execute the approved model order: pooled GARCH benchmark, fixed EWMA,
                # then HAR-RV challenger. All forecasts share identical OOS rows.
                fold_started = time.perf_counter()
                cache_key = (str(month), wf_scheme)
                if cache_key not in garch_fit_cache:
                    garch_fit_cache[cache_key] = _fit_pooled_garch(series, test_start, rolling)
                garch_params = garch_fit_cache[cache_key]
                garch_parameter_rows.append({
                    "horizon": horizon, "wf_scheme": wf_scheme, "fold_month": str(month),
                    **{k: v for k, v in garch_params.items() if k != "optimizer_message"},
                })

                garch_values, garch_statuses, ewma_values, ewma_statuses = [], [], [], []
                for _, row in test.iterrows():
                    history = _history_for_forecast(series[row.instrument_id], row.source_close_date, rolling)
                    garch_value, garch_status = (
                        _garch_forecast(history, garch_params, horizon)
                        if garch_params.get("status") == "OK"
                        else (np.nan, garch_params.get("status", "GARCH_UNAVAILABLE"))
                    )
                    ewma_value, ewma_status = _ewma_forecast(
                        history, float(garch_params.get("initial_variance", np.nan)), horizon
                    )
                    garch_values.append(garch_value)
                    garch_statuses.append(garch_status)
                    ewma_values.append(ewma_value)
                    ewma_statuses.append(ewma_status)

                try:
                    har_model = _fit_har(har_train)
                    har_values = _har_predict(har_model, test)
                except (ValueError, FloatingPointError, np.linalg.LinAlgError) as exc:
                    har_values = np.full(len(test), np.nan)
                    har_status = f"HAR_FIT_FAILED:{type(exc).__name__}"
                else:
                    har_status = "OK"

                for row_index, row in test.reset_index(drop=True).iterrows():
                    common = {
                        "decision_date": row.decision_date, "source_close_date": row.source_close_date,
                        "target_start_close_date": row[f"target_start_close_date_h{horizon}"],
                        "target_end_close_date": row[end_col],
                        "instrument_id": row.instrument_id, "horizon": horizon, "wf_scheme": wf_scheme,
                        "actual_rv": float(row.target),
                        "target_status": row[status_col],
                        "vendor_assumption": row[status_col] == "VENDOR_CONTINUOUS_ASSUMPTION",
                        "fold_month": str(month),
                    }
                    predictions_all.extend([
                        {**common, "model": "GARCH_1_1", "forecast_rv": garch_values[row_index], "forecast_status": garch_statuses[row_index]},
                        {**common, "model": "EWMA_0_94", "forecast_rv": ewma_values[row_index], "forecast_status": ewma_statuses[row_index]},
                        {**common, "model": "HAR_RV", "forecast_rv": har_values[row_index], "forecast_status": har_status},
                    ])
                fold_elapsed = time.perf_counter() - fold_started
                print(
                    f"[H3-B] H{horizon} {wf_scheme} {month}: "
                    f"{len(test):,} OOS rows, GARCH={garch_params.get('status')}, "
                    f"{fold_elapsed:.1f}s",
                    flush=True,
                )
                fold_rows.append({
                    "horizon": horizon, "wf_scheme": wf_scheme, "fold_month": str(month),
                    "train_rows": len(har_train), "test_rows": len(test),
                    "train_start": har_train.decision_date.min().date().isoformat(),
                    "train_end_decision_date": har_train.decision_date.max().date().isoformat(),
                    "test_start": test_start.date().isoformat(),
                    "test_end_exclusive": test_end.date().isoformat(),
                    "garch_status": garch_params.get("status"),
                    "garch_omega": garch_params.get("omega"),
                    "garch_alpha": garch_params.get("alpha"),
                    "garch_beta": garch_params.get("beta"),
                    "har_status": har_status, "fold_status": "OK",
                })

        for iid in ASSET_IDS:
            sub = panel.loc[panel.instrument_id.eq(iid)]
            coverage_rows.append({
                "horizon": horizon, "instrument_id": iid, "decision_rows": len(sub),
                "feature_valid_rows": int(sub.feature_status.eq("OK").sum()),
                "target_valid_rows": int(sub[status_col].isin(ACCEPTED_TARGET_STATUSES).sum()),
                "model_eligible_rows": int(len(frame.loc[frame.instrument_id.eq(iid)])),
                "first_valid_date": frame.loc[frame.instrument_id.eq(iid), "decision_date"].min(),
                "last_valid_date": frame.loc[frame.instrument_id.eq(iid), "decision_date"].max(),
            })

    predictions = pd.DataFrame(predictions_all)
    if not predictions.empty:
        predictions.to_csv(output_dir / "oos_predictions.csv", index=False)
    else:
        pd.DataFrame().to_csv(output_dir / "oos_predictions.csv", index=False)
    folds = pd.DataFrame(fold_rows)
    folds.to_csv(output_dir / "folds.csv", index=False)
    pd.DataFrame(garch_parameter_rows).to_csv(output_dir / "garch_parameters.csv", index=False)
    pd.DataFrame(coverage_rows).to_csv(output_dir / "coverage.csv", index=False)

    metric_rows = []
    if not predictions.empty:
        valid_predictions = predictions.loc[
            predictions.forecast_status.eq("OK") & predictions.forecast_rv.notna()
        ].copy()
        for (h, wf, model), group in valid_predictions.groupby(["horizon", "wf_scheme", "model"]):
            for iid in [*ASSET_IDS, "ALL_ASSETS"]:
                subset = group if iid == "ALL_ASSETS" else group.loc[group.instrument_id.eq(iid)]
                if subset.empty:
                    continue
                values = _metric_values(subset)
                ci = _block_ci(subset, bootstrap_repetitions, SEED + int(h) + len(iid))
                metric_rows.append({
                    "horizon": int(h), "wf_scheme": wf, "model": model,
                    "instrument_id": iid, **values,
                    "qlike_ci95_low": ci["qlike"][0], "qlike_ci95_high": ci["qlike"][1],
                    "mae_ci95_low": ci["mae"][0], "mae_ci95_high": ci["mae"][1],
                    "rmse_ci95_low": ci["rmse"][0], "rmse_ci95_high": ci["rmse"][1],
                })
    metrics = pd.DataFrame(metric_rows)
    if not metrics.empty:
        macro_rows = []
        for (h, wf, model), group in metrics.loc[
            metrics.instrument_id.isin(ASSET_IDS)
        ].groupby(["horizon", "wf_scheme", "model"]):
            macro_rows.append({
                "horizon": int(h), "wf_scheme": wf, "model": model,
                "instrument_id": "MACRO_AVERAGE",
                "n": int(group["n"].sum()), "n_instruments": int(group["instrument_id"].nunique()),
                "qlike": float(group["qlike"].mean()),
                "mae": float(group["mae"].mean()),
                "rmse": float(group["rmse"].mean()),
                "mean_forecast_realized_ratio": float(group["mean_forecast_realized_ratio"].mean()),
                "qlike_ci95_low": np.nan, "qlike_ci95_high": np.nan,
                "mae_ci95_low": np.nan, "mae_ci95_high": np.nan,
                "rmse_ci95_low": np.nan, "rmse_ci95_high": np.nan,
            })
        metrics = pd.concat([metrics, pd.DataFrame(macro_rows)], ignore_index=True)
    metrics.to_csv(output_dir / "metrics.csv", index=False)

    comparisons = []
    if not predictions.empty:
        for h in HORIZONS:
            for wf in ("expanding", "rolling_5y"):
                subset = predictions.loc[predictions.wf_scheme.eq(wf)]
                if subset.empty:
                    continue
                for model_a, model_b in (("GARCH_1_1", "EWMA_0_94"), ("HAR_RV", "GARCH_1_1")):
                    result = _paired_block_comparison(
                        subset, h, model_a, model_b, bootstrap_repetitions,
                        SEED + (0 if wf == "expanding" else 100),
                    )
                    comparisons.append({
                        "horizon": h, "wf_scheme": wf, "model_a": model_a,
                        "model_b": model_b, **result,
                    })
    comparison_frame = pd.DataFrame(comparisons)
    if not comparison_frame.empty:
        # Confirmatory family: two predeclared pairwise comparisons x two horizons
        # on the primary expanding-window run. Rolling-window comparisons are robustness.
        mask = comparison_frame.wf_scheme.eq("expanding")
        adjusted = _holm(comparison_frame.loc[mask, "p_value"].tolist())
        comparison_frame["holm_p_primary_family"] = np.nan
        comparison_frame.loc[mask, "holm_p_primary_family"] = adjusted
    comparison_frame.to_csv(output_dir / "paired_model_comparisons.csv", index=False)

    states = _pit_state_metrics(
        panel,
        predictions.loc[
            predictions.forecast_status.eq("OK") & predictions.forecast_rv.notna()
        ] if not predictions.empty else pd.DataFrame(
            columns=["decision_date", "instrument_id", "horizon", "model",
                     "actual_rv", "forecast_rv", "forecast_status"]
        ),
    )
    states.to_csv(output_dir / "pit_state_metrics.csv", index=False)

    run_metadata = {
        "experiment": "H3-B pooled quantitative volatility forecasting",
        "processing_version": metadata.get("processing_version"),
        "source_inventory_fingerprint": metadata.get("source_inventory_fingerprint"),
        "sample_upper_bound_inclusive": metadata.get("sample_upper_bound_inclusive"),
        "decision_timestamp_convention": "00:05 UTC; features use only closes strictly before decision date",
        "instruments": list(ASSET_IDS), "horizons": list(HORIZONS),
        "target": "sum of next H usable daily squared log returns",
        "target_scale": "cumulative horizon realized variance proxy, not intraday RV",
        "models": ["GARCH_1_1", "EWMA_0_94", "HAR_RV"],
        "garch_parameterization": "single pooled omega/alpha/beta and common pooled initialization; no instrument-specific parameters",
        "ewma_lambda": EWMA_LAMBDA,
        "har_features": [f"log_rv_{w}" for w in HAR_WINDOWS],
        "walk_forward": "monthly expanding primary; monthly rolling 5Y robustness; target-end purge",
        "primary_comparison_family": [
            "GARCH_1_1 vs EWMA_0_94 for H5 and H20",
            "HAR_RV vs GARCH_1_1 for H5 and H20",
        ],
        "primary_metric": "QLIKE = mean(ratio - log(ratio) - 1), ratio=max(actual/forecast, 1e-12), forecast floored at 1e-12; lower is better",
        "secondary_metrics": ["MAE", "RMSE"],
        "bootstrap_repetitions": bootstrap_repetitions,
        "bootstrap_block_dates": BOOTSTRAP_BLOCK_DATES,
        "seed": SEED,
        "vendor_assumption_instruments": ["BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO"],
        "limitations": [
            "daily close-to-close variance proxy, not intraday realized volatility",
            "vendor continuous futures assumptions are not validated same-contract returns or executable P&L",
            "no portfolio P&L or Risk Module survival claim",
        ],
    }
    (output_dir / "run_metadata.json").write_text(
        json.dumps(run_metadata, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    summary = {
        "panel_rows": int(len(panel)), "prediction_rows": int(len(predictions)),
        "fold_rows": int(len(folds)), "metric_rows": int(len(metrics)),
        "comparison_rows": int(len(comparison_frame)), "pit_state_rows": int(len(states)),
        "output_dir": str(output_dir), "report": str(DEFAULT_REPORT),
    }
    (output_dir / "run_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    from .summarize_h3b import build_report
    build_report(output_dir, DEFAULT_REPORT)
    summary["elapsed_seconds"] = round(time.perf_counter() - run_started, 2)
    (output_dir / "run_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[H3-B] Complete in {summary['elapsed_seconds']:.1f}s", flush=True)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run pooled H3-B volatility forecast experiment.")
    parser.add_argument("--input-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--min-train-years", type=int, default=MIN_TRAIN_YEARS)
    parser.add_argument("--rolling-years", type=int, default=ROLLING_YEARS)
    parser.add_argument("--bootstrap-repetitions", type=int, default=BOOTSTRAP_REPETITIONS)
    args = parser.parse_args()
    result = run_experiment(
        input_db=args.input_db, decision_panel_db=args.decision_panel_db,
        output_dir=args.output_dir, min_train_years=args.min_train_years,
        rolling_years=args.rolling_years, bootstrap_repetitions=args.bootstrap_repetitions,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
