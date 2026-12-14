from __future__ import annotations

import argparse
import json
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kendalltau
from statsmodels.tsa.arima.model import ARIMA

from .h4_common import (build_feature_target_panel, load_h4_inputs, walk_forward as trend_walk_forward)
from . import h4_linreg_slope, h4_momentum
from .volatility.data import DEFAULT_DB, DEFAULT_DECISION_DB

ROOT = Path(__file__).resolve().parents[2]
INSTRUMENT_ID = "CNYRUB_TOM"
HORIZONS = (5, 20)
MIN_PRETRAIN = 1260  # minimum usable daily returns
MIN_PRETRAIN_YEARS = 5
REFIT_EVERY = 21
CANDIDATES = ((0, 0), (1, 0), (0, 1), (1, 1))
BOOTSTRAP_BLOCK = 20
BOOTSTRAP_REPETITIONS = 9999
BOOTSTRAP_SEED = 20261214
RANDOM_DRAWS = 1000
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "h4_arima_cnyrub"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h4_cnyrub_arima_report.md"


def _circular_indices(n: int, reps: int, block: int, rng: np.random.Generator) -> np.ndarray:
    n_blocks = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(reps, n_blocks))
    offsets = np.arange(block)
    return ((starts[:, :, None] + offsets[None, None, :]) % n).reshape(reps, -1)[:, :n]


def paired_block_bootstrap(
    delta: np.ndarray, repetitions: int = BOOTSTRAP_REPETITIONS,
    block: int = BOOTSTRAP_BLOCK, seed: int = BOOTSTRAP_SEED,
) -> dict:
    """Paired circular MBB on the complete ordered timeline; negative delta favors ARIMA."""
    values = np.asarray(delta, dtype=float)
    n_timeline = len(values)
    n_valid = int(np.isfinite(values).sum())
    observed = float(np.nanmean(values)) if n_valid else np.nan
    if n_timeline < 2 * block or n_valid < 2:
        return {"n": n_valid, "timeline_n": n_timeline, "delta_mse": observed,
                "relative_mse_reduction": np.nan, "ci95_low": np.nan, "ci95_high": np.nan,
                "p_one_sided": np.nan, "valid_reps": 0}
    rng = np.random.default_rng(seed)
    boot = np.full(repetitions, np.nan)
    for start in range(0, repetitions, 256):
        count = min(256, repetitions - start)
        ix = _circular_indices(n_timeline, count, block, rng)
        sample = values[ix]
        denom = np.isfinite(sample).sum(axis=1)
        numer = np.nansum(sample, axis=1)
        boot[start:start + count] = np.divide(
            numer, denom, out=np.full(count, np.nan), where=denom > 0
        )
    boot = boot[np.isfinite(boot)]
    if not len(boot):
        lo = hi = p = np.nan
    else:
        lo, hi = np.quantile(boot, [0.025, 0.975])
        # Center the bootstrap distribution at the null boundary (mean delta = 0).
        centered = boot - observed
        p = (np.count_nonzero(centered <= observed) + 1) / (len(centered) + 1)
    return {"n": n_valid, "timeline_n": n_timeline, "delta_mse": observed,
            "ci95_low": float(lo), "ci95_high": float(hi),
            "p_one_sided": float(p), "valid_reps": int(len(boot))}


def bootstrap_correlation(
    actual: np.ndarray, forecast: np.ndarray, repetitions: int = BOOTSTRAP_REPETITIONS,
    block: int = BOOTSTRAP_BLOCK, seed: int = BOOTSTRAP_SEED + 900,
) -> dict:
    y = np.asarray(actual, float)
    p = np.asarray(forecast, float)
    if len(y) != len(p):
        raise ValueError("actual and forecast must have equal timeline length")
    mask = np.isfinite(y) & np.isfinite(p)
    n = int(mask.sum())
    observed = _corr(y[mask], p[mask]) if n else np.nan
    if len(y) < 2 * block or n < 20 or not np.isfinite(observed):
        return {"n": n, "predictive_ic": observed, "ci95_low": np.nan,
                "ci95_high": np.nan, "p_two_sided": np.nan, "valid_reps": 0}
    rng = np.random.default_rng(seed)
    boot = np.full(repetitions, np.nan)
    for start in range(0, repetitions, 256):
        count = min(256, repetitions - start)
        ix = _circular_indices(len(y), count, block, rng)
        for j, idx in enumerate(ix, start):
            m = mask[idx]
            if m.sum() >= 20:
                boot[j] = _corr(y[idx][m], p[idx][m])
    boot = boot[np.isfinite(boot)]
    if not len(boot):
        lo = hi = pv = np.nan
    else:
        lo, hi = np.quantile(boot, [0.025, 0.975])
        centered = boot - observed
        pv = (np.count_nonzero(np.abs(centered) >= abs(observed)) + 1) / (len(boot) + 1)
    return {"n": n, "predictive_ic": observed, "ci95_low": float(lo),
            "ci95_high": float(hi), "p_two_sided": float(pv), "valid_reps": int(len(boot))}


def _corr(y: np.ndarray, p: np.ndarray) -> float:
    if len(y) < 3 or np.std(y) <= 0 or np.std(p) <= 0:
        return float("nan")
    return float(np.corrcoef(y, p)[0, 1])


def holm(p_values: list[float], family_size: int = 10) -> list[float]:
    p = np.asarray(p_values, float)
    adjusted = np.full(len(p), np.nan)
    valid = np.flatnonzero(np.isfinite(p))
    order = valid[np.argsort(p[valid])]
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (family_size - rank) * p[idx])
        adjusted[idx] = min(1.0, running)
    return adjusted.tolist()


def build_target_panel(series, decision_dates: np.ndarray) -> pd.DataFrame:
    """CNY/RUB only; strict-prior origin and forward labels that do not cross segments."""
    rows = []
    seen_source_dates: set[str] = set()
    for raw_decision in decision_dates:
        decision = np.datetime64(raw_decision, "D")
        prior = int(np.searchsorted(series.dates, decision, side="left") - 1)
        future = int(np.searchsorted(series.dates, decision, side="left"))
        if prior < 0:
            continue
        source_date = series.dates[prior]
        source_key = str(source_date)
        if source_key in seen_source_dates:
            continue
        seen_source_dates.add(source_key)
        row = {"decision_date": pd.Timestamp(decision),
               "source_close_date": pd.Timestamp(source_date),
               "source_index": prior,
               "continuity_segment": int(series.segments[prior])}
        for h in HORIZONS:
            end = future + h - 1
            value, end_date = np.nan, pd.NaT
            if end < len(series.dates):
                target = series.returns[future:future + h]
                end_date = pd.Timestamp(series.dates[end])
                if (len(target) == h and np.isfinite(target).all()
                        and series.segments[prior] == series.segments[end]):
                    value = float(target.sum())
            row[f"actual_h{h}"] = value
            row[f"target_end_h{h}"] = end_date
        rows.append(row)
    if not rows:
        raise RuntimeError("No CNY/RUB decision origins were constructed")
    return pd.DataFrame(rows).sort_values("decision_date").reset_index(drop=True)


def _fit_candidate(values: np.ndarray, order: tuple[int, int]) -> tuple[object | None, float, str | None]:
    p, q = order
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            model = ARIMA(values, order=(p, 0, q), trend="c",
                          enforce_stationarity=True, enforce_invertibility=True)
            result = model.fit()
        converged = bool(getattr(result, "mle_retvals", {}).get("converged", True))
        aic = float(result.aic)
        if not converged or not np.isfinite(aic):
            return None, np.inf, "non_converged_or_nonfinite_aic"
        return result, aic, None
    except Exception as exc:  # failures are captured per registered candidate
        return None, np.inf, f"{type(exc).__name__}: {exc}"


def select_arima(values: np.ndarray, min_train: int = MIN_PRETRAIN) -> tuple[object | None, tuple[int, int] | None, dict]:
    """AIC selection across the frozen four-model family, on training data only."""
    x = np.asarray(values, float)
    if x.ndim != 1 or len(x) < min_train or not np.isfinite(x).all():
        raise ValueError(f"ARIMA training series must contain >= {min_train} finite returns")
    candidates = []
    best = None
    for order in CANDIDATES:
        fitted, aic, error = _fit_candidate(x, order)
        candidates.append({"p": order[0], "q": order[1], "aic": aic,
                           "converged": fitted is not None, "error": error})
        if fitted is not None and (best is None or aic < best[0]):
            best = (aic, fitted, order)
    if best is None:
        return None, None, {"candidates": candidates, "failure": "all_candidates_failed"}
    return best[1], best[2], {"candidates": candidates, "selected_aic": best[0]}


def _forecast_sum(result, horizon: int) -> float:
    forecast = np.asarray(result.get_forecast(steps=horizon).predicted_mean, float)
    if len(forecast) != horizon or not np.isfinite(forecast).all():
        return np.nan
    return float(forecast.sum())


def _random_expected_loss(actual: float, history_targets: np.ndarray,
                          rng: np.random.Generator, draws: int = RANDOM_DRAWS) -> float:
    hist = np.asarray(history_targets, float)
    hist = hist[np.isfinite(hist)]
    if not len(hist):
        return np.nan
    simulated = rng.choice(hist, size=draws, replace=True)
    return float(np.mean(np.square(actual - simulated)))


def walk_forward(panel: pd.DataFrame, series, min_pretrain: int = MIN_PRETRAIN,
                 random_draws: int = RANDOM_DRAWS, seed: int = BOOTSTRAP_SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    if min_pretrain < 2 or random_draws < 1:
        raise ValueError("invalid walk-forward settings")
    out = []
    fit_log = []
    rng = np.random.default_rng(seed)
    panel = panel.copy()
    panel["fold_month"] = pd.to_datetime(panel.decision_date).dt.to_period("M")
    for month in sorted(panel.fold_month.unique()):
        month_rows = panel.loc[panel.fold_month.eq(month)].sort_values("decision_date")
        first_origin = month_rows.iloc[0]
        segment = int(first_origin.continuity_segment)
        first_source_idx = int(first_origin.source_index)
        segment_mask = (series.segments[:first_source_idx + 1] == segment)
        raw_segment_returns = series.returns[:first_source_idx + 1][segment_mask]
        raw_segment_dates = series.dates[:first_source_idx + 1][segment_mask]
        # The first close in a continuity segment has no preceding return; any later
        # missing return is not silently removed because that would bridge a gap.
        if len(raw_segment_returns) and not np.isfinite(raw_segment_returns[1:]).all():
            raise RuntimeError(
                f"Unexpected missing return inside continuity segment {segment}; "
                "refusing to compress the ARIMA training timeline"
            )
        valid_return_mask = np.isfinite(raw_segment_returns)
        segment_returns = raw_segment_returns[valid_return_mask]
        valid_return_dates = raw_segment_dates[valid_return_mask]
        train_start_date = pd.Timestamp(valid_return_dates[0]) if len(valid_return_dates) else pd.NaT
        train_end_date = pd.Timestamp(series.dates[first_source_idx])
        five_year_cutoff = train_end_date - pd.DateOffset(years=MIN_PRETRAIN_YEARS)
        train_span_days = int((train_end_date - train_start_date).days) if len(valid_return_dates) else 0
        has_five_calendar_years = bool(len(valid_return_dates) and train_start_date <= five_year_cutoff)
        if len(segment_returns) < min_pretrain or not has_five_calendar_years:
            fit_log.append({"fold_month": str(month), "status": "INSUFFICIENT_PRETRAIN",
                            "train_n": int(len(segment_returns)), "train_start_date": str(train_start_date),
                            "train_end_date": str(train_end_date), "train_span_days": train_span_days,
                            "selected_p": np.nan, "selected_q": np.nan,
                            "fit_failures": 0, "candidate_attempts": 0})
            for _, row in month_rows.iterrows():
                for h in HORIZONS:
                    out.append(_empty_prediction(row, h, len(segment_returns), "insufficient_pretrain"))
            continue

        fitted, selected_order, selection = select_arima(segment_returns, min_train=min_pretrain)
        fit_failures = sum(not c["converged"] for c in selection["candidates"])
        fit_log.append({"fold_month": str(month), "status": "FITTED" if fitted is not None else "FIT_FAILED",
                        "train_n": int(len(segment_returns)),
                        "train_start_date": str(train_start_date), "train_end_date": str(train_end_date),
                        "train_span_days": train_span_days,
                        "selected_p": selected_order[0] if selected_order else np.nan,
                        "selected_q": selected_order[1] if selected_order else np.nan,
                        "selected_aic": selection.get("selected_aic", np.nan),
                        "fit_failures": int(fit_failures), "candidate_attempts": len(CANDIDATES),
                        "candidate_aic_json": json.dumps(selection["candidates"], sort_keys=True)})
        if fitted is None:
            for _, row in month_rows.iterrows():
                for h in HORIZONS:
                    out.append(_empty_prediction(row, h, len(segment_returns), "all_arima_candidates_failed"))
            continue

        last_updated_idx = first_source_idx
        current_result = fitted
        # Both horizons share one fit and one sequentially updated state-space filter.
        for _, row in month_rows.iterrows():
            source_idx = int(row.source_index)
            if source_idx < last_updated_idx:
                raise AssertionError("decision origins are not chronological")
            if source_idx > last_updated_idx:
                new_returns = series.returns[last_updated_idx + 1:source_idx + 1]
                new_segments = series.segments[last_updated_idx + 1:source_idx + 1]
                if (not len(new_returns) or not np.isfinite(new_returns).all()
                        or not np.all(new_segments == segment)):
                    for h in HORIZONS:
                        out.append(_empty_prediction(row, h, len(segment_returns), "state_update_gap"))
                    # Do not advance the filter index: later attempts must not skip missing observations.
                    continue
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        current_result = current_result.append(new_returns, refit=False)
                    last_updated_idx = source_idx
                except Exception:
                    for h in HORIZONS:
                        out.append(_empty_prediction(row, h, len(segment_returns), "state_update_failed"))
                    # Keep last_updated_idx unchanged so no later forecast silently skips data.
                    continue
            for h in HORIZONS:
                actual = row[f"actual_h{h}"]
                target_end = row[f"target_end_h{h}"]
                hist = panel.loc[
                    panel.decision_date.lt(row.decision_date)
                    & panel.continuity_segment.eq(segment)
                    & panel[f"target_end_h{h}"].notna()
                    & panel[f"target_end_h{h}"].lt(row.decision_date),
                    f"actual_h{h}",
                ].to_numpy(float)
                hist = hist[np.isfinite(hist)]
                try:
                    forecast = _forecast_sum(current_result, h)
                    status = "OK" if np.isfinite(forecast) else "FORECAST_FAILED"
                except Exception:
                    forecast, status = np.nan, "FORECAST_FAILED"
                expanding_mean = float(hist.mean()) if len(hist) else np.nan
                random_loss = (_random_expected_loss(float(actual), hist, rng, random_draws)
                               if np.isfinite(actual) else np.nan)
                out.append({
                    "instrument_id": INSTRUMENT_ID, "horizon": h,
                    "decision_date": row.decision_date, "source_close_date": row.source_close_date,
                    "target_end_date": target_end, "actual": actual,
                    "forecast_arima": forecast, "forecast_zero": 0.0,
                    "forecast_expanding_mean": expanding_mean,
                    "random_expected_squared_error": random_loss,
                    "train_n": int(len(segment_returns)), "fold_month": str(month),
                    "selected_p": selected_order[0], "selected_q": selected_order[1],
                    "forecast_status": status,
                })
    predictions = pd.DataFrame(out)
    if predictions.empty:
        raise RuntimeError("Walk-forward generated no forecast rows")
    predictions = predictions.sort_values(["horizon", "decision_date"]).reset_index(drop=True)
    return predictions, pd.DataFrame(fit_log)


def summarize(predictions: pd.DataFrame, repetitions: int = BOOTSTRAP_REPETITIONS) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    metric_rows, annual_rows, paired_rows, ic_rows = [], [], [], []
    for h in HORIZONS:
        g = predictions.loc[predictions.horizon.eq(h)].sort_values("decision_date").copy()
        forecast_specs = [
            ("arima", "forecast_arima"), ("zero", "forecast_zero"),
            ("expanding_mean", "forecast_expanding_mean"),
            ("momentum20", "forecast_momentum20"),
            ("linreg_slope60", "forecast_linreg_slope60"),
        ]
        for name, col in forecast_specs:
            ok = np.isfinite(g.actual.to_numpy(float)) & np.isfinite(g[col].to_numpy(float))
            y, p = g.loc[ok, "actual"].to_numpy(float), g.loc[ok, col].to_numpy(float)
            mse = float(np.mean((y - p) ** 2)) if len(y) else np.nan
            metric_rows.append({"horizon": h, "forecast": name, "n": int(len(y)),
                                "mse": mse, "rmse": float(np.sqrt(mse)) if np.isfinite(mse) else np.nan,
                                "mae": float(np.mean(np.abs(y - p))) if len(y) else np.nan,
                                "predictive_ic": _corr(y, p)})
        ic = bootstrap_correlation(
            g.actual.to_numpy(float), g.forecast_arima.to_numpy(float),
            repetitions=repetitions, seed=BOOTSTRAP_SEED + h + 900
        )
        ic_rows.append({"horizon": h, **ic})

        for baseline in ("zero", "expanding_mean", "momentum20", "linreg_slope60", "random"):
            if baseline == "random":
                base_loss = g.random_expected_squared_error.to_numpy(float)
            else:
                base_col = {
                    "zero": "forecast_zero",
                    "expanding_mean": "forecast_expanding_mean",
                    "momentum20": "forecast_momentum20",
                    "linreg_slope60": "forecast_linreg_slope60",
                }[baseline]
                base_loss = np.square(g.actual.to_numpy(float) - g[base_col].to_numpy(float))
            arima_loss = np.square(g.actual.to_numpy(float) - g.forecast_arima.to_numpy(float))
            delta = arima_loss - base_loss
            delta[~(np.isfinite(arima_loss) & np.isfinite(base_loss))] = np.nan
            result = paired_block_bootstrap(delta, repetitions=repetitions,
                                             seed=BOOTSTRAP_SEED + h * 10 + len(paired_rows))
            paired_mask = np.isfinite(arima_loss) & np.isfinite(base_loss)
            baseline_mse = float(np.mean(base_loss[paired_mask])) if paired_mask.any() else np.nan
            arima_mse = float(np.mean(arima_loss[paired_mask])) if paired_mask.any() else np.nan
            result["relative_mse_reduction"] = (
                1.0 - arima_mse / baseline_mse
                if np.isfinite(baseline_mse) and baseline_mse > 0 and np.isfinite(arima_mse) else np.nan
            )
            paired_rows.append({"horizon": h, "baseline": baseline, **result})
        dated = g.assign(year=pd.to_datetime(g.decision_date).dt.year)
        for year, yg in dated.groupby("year"):
            valid_actual = np.isfinite(yg.actual.to_numpy(float))
            arima_valid = valid_actual & np.isfinite(yg.forecast_arima.to_numpy(float))
            for name, col in (("arima", "forecast_arima"), ("zero", "forecast_zero"),
                              ("expanding_mean", "forecast_expanding_mean"),
                              ("momentum20", "forecast_momentum20"),
                              ("linreg_slope60", "forecast_linreg_slope60")):
                mask = arima_valid & np.isfinite(yg[col].to_numpy(float))
                yy, pp = yg.loc[mask, "actual"].to_numpy(float), yg.loc[mask, col].to_numpy(float)
                mm = float(np.mean((yy - pp) ** 2)) if len(yy) else np.nan
                annual_rows.append({"horizon": h, "year": int(year), "forecast": name,
                                    "n": int(len(yy)), "mse": mm, "predictive_ic": _corr(yy, pp)})
            # Random baseline is expected loss, not a single random point forecast.
            rr = yg.random_expected_squared_error.to_numpy(float)
            rr = rr[arima_valid & np.isfinite(rr)]
            annual_rows.append({"horizon": h, "year": int(year), "forecast": "random_expected",
                                "n": int(len(rr)),
                                "mse": float(np.mean(rr)) if len(rr) else np.nan,
                                "predictive_ic": np.nan})
    paired = pd.DataFrame(paired_rows)
    paired["holm_p_family10"] = holm(paired.p_one_sided.tolist(), family_size=10)
    annual = pd.DataFrame(annual_rows)
    # ICIR is a descriptive ratio across annual predictive-IC observations, not cross-sectional ICIR.
    for h in HORIZONS:
        vals = annual.loc[(annual.horizon.eq(h)) & (annual.forecast.eq("arima")), "predictive_ic"].dropna()
        icir = float(vals.mean() / vals.std(ddof=1)) if len(vals) >= 3 and vals.std(ddof=1) > 0 else np.nan
        ic_rows.append({"horizon": h, "metric": "annual_icir_descriptive", "annual_icir": icir,
                        "annual_ic_n": int(len(vals))})
    ic_frame = pd.DataFrame(ic_rows)
    main_ic = ic_frame.loc[ic_frame.get("metric", pd.Series(index=ic_frame.index, dtype=object)).isna()].copy()
    main_ic["holm_p_ic_family2"] = holm(main_ic.p_two_sided.tolist(), family_size=2)
    ic_frame.loc[main_ic.index, "holm_p_ic_family2"] = main_ic.holm_p_ic_family2
    return pd.DataFrame(metric_rows), annual, paired, ic_frame


def annual_robustness(annual: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for h in HORIZONS:
        sub = annual.loc[annual.horizon.eq(h)].pivot(index="year", columns="forecast", values="mse")
        # A horizon may have no annual rows in a focused fixture or a sparse run.
        # Reindex keeps the diagnostic schema stable when forecast columns are absent.
        sub = sub.reindex(columns=["arima", "zero", "expanding_mean"])
        sub = sub.dropna(subset=["arima", "zero", "expanding_mean"])
        benchmark = sub[["zero", "expanding_mean"]].min(axis=1)
        ratio = sub.arima / benchmark.replace(0, np.nan)
        tau = float(kendalltau(ratio.index.to_numpy(float), ratio.to_numpy(float)).statistic) if len(ratio) >= 3 else np.nan
        # A persistent upward drift in ARIMA/best-baseline MSE ratio is the prespecified degradation warning.
        monotonic = bool(len(ratio) >= 5 and np.isfinite(tau) and tau >= 0.6
                         and ratio.iloc[-1] > ratio.iloc[0])
        ic_series = annual.loc[
            annual.horizon.eq(h) & annual.forecast.eq("arima"),
            ["year", "predictive_ic"]
        ].dropna().sort_values("year").set_index("year").predictive_ic
        ic_tau = float(kendalltau(ic_series.index.to_numpy(float), ic_series.to_numpy(float)).statistic) if len(ic_series) >= 3 else np.nan
        ic_monotonic = bool(len(ic_series) >= 5 and np.isfinite(ic_tau)
                            and ic_tau <= -0.6 and ic_series.iloc[-1] < ic_series.iloc[0])
        rows.append({"horizon": h, "annual_years": int(len(ratio)),
                     "kendall_tau_error_ratio": tau,
                     "first_year_error_ratio": float(ratio.iloc[0]) if len(ratio) else np.nan,
                     "last_year_error_ratio": float(ratio.iloc[-1]) if len(ratio) else np.nan,
                     "monotonic_error_degradation_flag": monotonic,
                     "kendall_tau_annual_ic": ic_tau,
                     "first_year_ic": float(ic_series.iloc[0]) if len(ic_series) else np.nan,
                     "last_year_ic": float(ic_series.iloc[-1]) if len(ic_series) else np.nan,
                     "monotonic_ic_degradation_flag": ic_monotonic,
                     "monotonic_degradation_flag": bool(monotonic or ic_monotonic),
                     "annual_error_ratio_json": json.dumps({str(int(k)): float(v) for k, v in ratio.items()}),
                     "annual_ic_json": json.dumps({str(int(k)): float(v) for k, v in ic_series.items()})})
    return pd.DataFrame(rows)


def _empty_prediction(row, horizon: int, train_n: int, status: str) -> dict:
    return {"instrument_id": INSTRUMENT_ID, "horizon": horizon,
            "decision_date": row.decision_date, "source_close_date": row.source_close_date,
            "target_end_date": row[f"target_end_h{horizon}"],
            "actual": row[f"actual_h{horizon}"], "forecast_arima": np.nan,
            "forecast_zero": 0.0, "forecast_expanding_mean": np.nan,
            "random_expected_squared_error": np.nan, "train_n": train_n,
            "fold_month": str(row.fold_month), "selected_p": np.nan, "selected_q": np.nan,
            "forecast_status": status}


def write_report(path: Path, predictions: pd.DataFrame, fits: pd.DataFrame,
                 metrics: pd.DataFrame, annual: pd.DataFrame, paired: pd.DataFrame,
                 ic: pd.DataFrame, robustness: pd.DataFrame, repetitions: int) -> None:
    def f(x): return "NA" if pd.isna(x) else f"{x:.7g}"
    lines = [
        "# H4 CNY/RUB — ARIMA expanding walk-forward",
        "",
        "Status: generated by the local experiment; results require independent review.",
        "",
        "## Frozen protocol",
        "",
        "- Instrument: CNYRUB_TOM only; fit TOM log returns, d=0, no price-level ARIMA.",
        "- Expanding WF; five-year minimum pretraining (1,260 usable daily returns); refit at each calendar-month boundary (about 21 usable observations).",
        "- At each monthly refit, AIC selects only among ARIMA(0,0,0), (1,0,0), (0,0,1), (1,0,1), each with a mean; selection uses training data only.",
        "- Parameters remain fixed between monthly refits; state-space filter is updated with newly observed returns without parameter refitting.",
        "- H5 and H20 cumulative-return forecasts; targets cannot cross continuity breaks.",
        "- Baselines: zero, expanding historical mean, previously frozen H4-A Momentum-20 and LinReg-slope-60 OOS forecasts (matched by date), plus train-only random forecast distribution.",
        f"- Random baseline: {RANDOM_DRAWS} train-only empirical draws per origin; paired loss uses expected squared error across draws.",
        f"- Paired circular moving-block bootstrap: block={BOOTSTRAP_BLOCK}, repetitions={repetitions}, seed={BOOTSTRAP_SEED}; Holm family=10 (5 baselines × 2 horizons).",
        "- Predictive IC is time-series Pearson correlation, not cross-sectional Rank IC. Annual ICIR is descriptive only.",
        "- Annual isolated failures are permitted; sustained deterioration in the ARIMA/best-baseline MSE ratio or annual predictive IC is flagged.",
        "",
        "## OOS forecast metrics",
        "",
        "| H | Forecast | N | MSE | RMSE | MAE | Predictive IC |",
        "|---:|---|---:|---:|---:|---:|---:|",
    ]
    for r in metrics.itertuples():
        lines.append(f"| H{r.horizon} | {r.forecast} | {r.n} | {f(r.mse)} | {f(r.rmse)} | {f(r.mae)} | {f(r.predictive_ic)} |")
    lines += ["", "## Paired forecast-error comparisons", "",
              "Negative ΔMSE means ARIMA has lower squared error. The random comparator is expected loss over draws, not a single random forecast.",
              "",
              "| H | Baseline | N | ΔMSE | Relative MSE reduction | 95% block CI | one-sided p | Holm p (10) |",
              "|---:|---|---:|---:|---:|---:|---:|---:|"]
    for r in paired.itertuples():
        lines.append(f"| H{r.horizon} | {r.baseline} | {r.n} | {f(r.delta_mse)} | {f(r.relative_mse_reduction)} | [{f(r.ci95_low)}, {f(r.ci95_high)}] | {f(r.p_one_sided)} | {f(r.holm_p_family10)} |")
    lines += ["", "## Predictive IC and annual ICIR", "",
              "| H | Predictive IC | 95% block CI | raw p | Holm p (2 horizons) | N |",
              "|---:|---:|---:|---:|---:|---:|"]
    for r in ic.loc[ic.get("metric", pd.Series(index=ic.index, dtype=object)).isna()].itertuples():
        lines.append(f"| H{r.horizon} | {f(r.predictive_ic)} | [{f(r.ci95_low)}, {f(r.ci95_high)}] | {f(r.p_two_sided)} | {f(r.holm_p_ic_family2)} | {r.n} |")
    for r in ic.loc[ic.get("metric", pd.Series(index=ic.index, dtype=object)).eq("annual_icir_descriptive")].itertuples():
        lines.append(f"| H{r.horizon} annual ICIR | {f(r.annual_icir)} | descriptive | NA | {r.annual_ic_n} annual ICs |")
    lines += ["", "## Annual stability", "",
              "| H | Year | Forecast | N | MSE | Predictive IC |",
              "|---:|---:|---|---:|---:|---:|"]
    for r in annual.sort_values(["horizon", "year", "forecast"]).itertuples():
        lines.append(f"| H{r.horizon} | {r.year} | {r.forecast} | {r.n} | {f(r.mse)} | {f(r.predictive_ic)} |")
    lines += ["", "## Monotonic degradation diagnostic", "",
              "| H | Years | Error-ratio tau | First ratio | Last ratio | Annual-IC tau | First IC | Last IC | Degradation flag |",
              "|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for r in robustness.itertuples():
        lines.append(f"| H{r.horizon} | {r.annual_years} | {f(r.kendall_tau_error_ratio)} | {f(r.first_year_error_ratio)} | {f(r.last_year_error_ratio)} | {f(r.kendall_tau_annual_ic)} | {f(r.first_year_ic)} | {f(r.last_year_ic)} | {r.monotonic_degradation_flag} |")
    lines += ["", "## Monthly model selection and coverage", "",
              f"- Monthly refit rows: {len(fits)}; fitted months: {int(fits.status.eq('FITTED').sum())}; failed/insufficient months: {int((~fits.status.eq('FITTED')).sum())}.",
              f"- OOS prediction rows (both horizons): {len(predictions)}.",
              "- See machine-readable monthly fit log for selected orders, AIC and candidate failures.",
              "",
              "## Interpretation limits",
              "",
              "- AIC selects among the registered candidate family; it is not evidence of OOS predictive skill.",
              "- Random baseline is a diagnostic floor. Beating random alone is not survival.",
              "- Survival gate: Holm-adjusted p<0.05 against zero and expanding-mean baselines; predictive IC point estimate >0.02 and Holm-adjusted IC p<0.05 across H5/H20; practical error effect is judged from relative MSE reduction and its confidence interval, without an arbitrary absolute MSE cutoff.",
              "- A statistically significant but negligible MSE gain is not a practically meaningful result; inspect relative MSE reduction and its interval.",
              "- Annual isolated bad years are allowed; a persistent monotonic deterioration warning is shown separately and is not triggered by a single failed year.",
              "- Cross-sectional Rank IC/ICIR is not applicable to one univariate instrument. Annual ICIR is only a descriptive time-series summary.",
              "- The assistant did not run the local SQLite experiment. This report must be generated by the user's local run.",
              ""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def run_experiment(input_db: Path = DEFAULT_DB, decision_panel_db: Path = DEFAULT_DECISION_DB,
                   output_dir: Path = DEFAULT_OUT, report_path: Path = DEFAULT_REPORT,
                   min_pretrain: int = MIN_PRETRAIN,
                   bootstrap_repetitions: int = BOOTSTRAP_REPETITIONS,
                   random_draws: int = RANDOM_DRAWS) -> dict:
    if min_pretrain < 2 or bootstrap_repetitions < 1 or random_draws < 1:
        raise ValueError("all run settings must be positive")
    started = time.perf_counter()
    metadata, series, decision_dates = load_h4_inputs(input_db, decision_panel_db)
    panel = build_target_panel(series, decision_dates)
    predictions, fits = walk_forward(panel, series, min_pretrain,
                                     random_draws, BOOTSTRAP_SEED)
    # Reuse the already-tested H4-A implementations as matched OOS comparators.
    trend_specs = [
        (h4_momentum.FEATURE_NAME, h4_momentum.feature_value, "returns", "forecast_momentum20"),
        (h4_linreg_slope.FEATURE_NAME, h4_linreg_slope.feature_value, "price", "forecast_linreg_slope60"),
    ]
    for feature_name, feature_fn, feature_kind, output_col in trend_specs:
        trend_panel = build_feature_target_panel(
            series, decision_dates, feature_name, feature_fn, feature_kind
        )
        trend_oos = trend_walk_forward(trend_panel, feature_name, min_train_rows=756)
        comparator = trend_oos[["horizon", "decision_date", "forecast_model"]].rename(
            columns={"forecast_model": output_col}
        )
        predictions = predictions.merge(comparator, on=["horizon", "decision_date"],
                                         how="left", validate="one_to_one")
    metrics, annual, paired, ic = summarize(predictions, bootstrap_repetitions)
    robustness = annual_robustness(annual)
    output_dir.mkdir(parents=True, exist_ok=True)
    panel.to_csv(output_dir / "feature_target_panel.csv", index=False)
    predictions.to_csv(output_dir / "oos_predictions.csv", index=False)
    fits.to_csv(output_dir / "monthly_fit_log.csv", index=False)
    metrics.to_csv(output_dir / "oos_metrics.csv", index=False)
    annual.to_csv(output_dir / "annual_oos_metrics.csv", index=False)
    paired.to_csv(output_dir / "paired_baseline_tests.csv", index=False)
    ic.to_csv(output_dir / "predictive_ic_inference.csv", index=False)
    robustness.to_csv(output_dir / "annual_robustness.csv", index=False)
    write_report(report_path, predictions, fits, metrics, annual, paired,
                 ic, robustness, bootstrap_repetitions)
    run_meta = {
        "status": "COMPLETED", "instrument_id": INSTRUMENT_ID,
        "processing_version": metadata.get("processing_version"),
        "source_inventory_fingerprint": metadata.get("source_inventory_fingerprint"),
        "sample_upper_bound_inclusive": metadata.get("sample_upper_bound_inclusive"),
        "horizons": list(HORIZONS), "candidate_orders": [list(x) for x in CANDIDATES],
        "min_pretrain": min_pretrain, "refit_cadence": "calendar_month",
        "nominal_observations_per_month": REFIT_EVERY,
        "bootstrap_block": BOOTSTRAP_BLOCK, "bootstrap_repetitions": bootstrap_repetitions,
        "bootstrap_seed": BOOTSTRAP_SEED, "random_draws_per_origin": random_draws,
        "inference_status": "PREREGISTERED" if bootstrap_repetitions == BOOTSTRAP_REPETITIONS else "SMOKE_NON_INFERENTIAL",
        "decision_dates": int(len(decision_dates)), "usable_instrument_observations": int(len(series.dates)),
        "oos_prediction_rows": int(len(predictions)),
        "monthly_fit_rows": int(len(fits)),
        "monthly_fit_successes": int(fits.status.eq("FITTED").sum()),
        "monthly_fit_failures": int((~fits.status.eq("FITTED")).sum()),
        "matched_trend_comparators": ["Momentum-20", "LinReg-slope-60"],
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "note": "User-local SQLite execution required; code commit does not imply runtime verification."
    }
    (output_dir / "run_metadata.json").write_text(json.dumps(run_meta, indent=2, sort_keys=True), encoding="utf-8")
    return run_meta


def main() -> None:
    parser = argparse.ArgumentParser(description="H4 CNY/RUB ARIMA monthly expanding walk-forward")
    parser.add_argument("--input-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--min-pretrain", type=int, default=MIN_PRETRAIN)
    parser.add_argument("--bootstrap-repetitions", type=int, default=BOOTSTRAP_REPETITIONS)
    parser.add_argument("--random-draws", type=int, default=RANDOM_DRAWS)
    args = parser.parse_args()
    result = run_experiment(args.input_db, args.decision_panel_db, args.output_dir,
                            args.report, args.min_pretrain,
                            args.bootstrap_repetitions, args.random_draws)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
