from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage3_c4_common import ASSET_IDS, HORIZONS

ALPHA = 0.05
TAU = 0.95
BOOTSTRAP_BLOCK_DAYS = 40
BOOTSTRAP_REPETITIONS = 9_999
BOOTSTRAP_SEED = 29
MIN_NONOVERLAPPING_BLOCKS = 30
MIN_OOS_EXCEEDANCES = 30
MIN_FORECAST_COVERAGE = 0.80
MIN_POT_EXCEEDANCE_CLUSTERS = 20
CHALLENGERS = ("STUDENT_T_GARCH_1_1", "QUANTILE_REGRESSION", "POT_GPD")
BASELINES = ("EWMA_GAUSSIAN", "GAUSSIAN_GARCH_1_1")
MODEL_IDS = BASELINES + CHALLENGERS


def pinball_loss(actual: np.ndarray, forecast: np.ndarray, tau: float = TAU) -> np.ndarray:
    """Elementwise quantile pinball loss under positive-loss convention."""
    y = np.asarray(actual, dtype=float)
    q = np.asarray(forecast, dtype=float)
    if y.shape != q.shape:
        raise ValueError("actual and forecast arrays must have identical shapes")
    if not 0.0 < tau < 1.0:
        raise ValueError("tau must be strictly between zero and one")
    error = y - q
    return np.where(error >= 0.0, tau * error, (tau - 1.0) * error)


def fz0_score(
    actual_loss: np.ndarray,
    var_loss: np.ndarray,
    es_loss: np.ndarray,
    alpha: float = ALPHA,
) -> np.ndarray:
    """FZ0 joint VaR/ES score for positive losses; lower is better."""
    y = np.asarray(actual_loss, dtype=float)
    v = np.asarray(var_loss, dtype=float)
    e = np.asarray(es_loss, dtype=float)
    if y.shape != v.shape or y.shape != e.shape:
        raise ValueError("actual, VaR and ES arrays must have identical shapes")
    if not 0.0 < alpha < 0.5:
        raise ValueError("alpha must be between zero and one half")
    if np.any(~np.isfinite(y)) or np.any(~np.isfinite(v)) or np.any(~np.isfinite(e)):
        raise ValueError("FZ0 inputs must be finite")
    if np.any(e <= 0.0) or np.any(v <= 0.0) or np.any(e < v):
        raise ValueError("positive-loss FZ0 requires ES >= VaR > 0")
    indicator = (y > v).astype(float)
    return indicator * (y - v) / (alpha * e) + v / e + np.log(e) - 1.0


def holm_adjust(p_values: list[float] | np.ndarray) -> np.ndarray:
    """Holm step-down adjusted p-values, retaining all supplied family slots."""
    p = np.asarray(p_values, dtype=float)
    if p.ndim != 1 or np.any(~np.isfinite(p)) or np.any((p < 0.0) | (p > 1.0)):
        raise ValueError("p-values must be a finite one-dimensional array in [0, 1]")
    n = len(p)
    if n == 0:
        return p.copy()
    order = np.argsort(p, kind="mergesort")
    ordered = p[order]
    adjusted_ordered = np.maximum.accumulate((n - np.arange(n)) * ordered)
    adjusted_ordered = np.minimum(adjusted_ordered, 1.0)
    adjusted = np.empty(n, dtype=float)
    adjusted[order] = adjusted_ordered
    return adjusted


def _calendar_blocks(dates: np.ndarray, block_days: int) -> list[np.ndarray]:
    """All non-wrapping moving blocks with a complete calendar span in the sample."""
    if block_days < 1:
        raise ValueError("block_days must be positive")
    values = pd.to_datetime(np.asarray(dates)).to_numpy(dtype="datetime64[ns]")
    if len(values) == 0:
        return []
    order = np.argsort(values, kind="mergesort")
    values = values[order]
    starts = np.flatnonzero(np.r_[True, values[1:] != values[:-1]])
    unique_dates = values[starts]
    last = unique_dates[-1]
    delta = np.timedelta64(int(block_days), "D")
    blocks: list[np.ndarray] = []
    for start_date in unique_dates:
        end_date = start_date + delta
        if end_date > last + np.timedelta64(1, "D"):
            continue
        left = int(np.searchsorted(values, start_date, side="left"))
        right = int(np.searchsorted(values, end_date, side="left"))
        if right > left:
            blocks.append(order[left:right])
    return blocks


def nonoverlapping_calendar_block_count(
    dates: np.ndarray,
    block_days: int = BOOTSTRAP_BLOCK_DAYS,
) -> int:
    """Count occupied, non-overlapping calendar bins anchored at the first date."""
    if block_days < 1:
        raise ValueError("block_days must be positive")
    values = pd.DatetimeIndex(pd.to_datetime(np.asarray(dates))).dropna().sort_values().unique()
    if len(values) == 0:
        return 0
    start = pd.Timestamp(values[0]).normalize()
    last = pd.Timestamp(values[-1]).normalize()
    count = 0
    cursor = start
    while cursor + pd.Timedelta(days=block_days - 1) <= last:
        end = cursor + pd.Timedelta(days=block_days)
        if np.any((values >= cursor) & (values < end)):
            count += 1
        cursor = end
    return int(count)


@dataclass(frozen=True)
class BootstrapResult:
    status: str
    estimate: float
    ci_lower: float
    ci_upper: float
    p_one_sided: float
    repetitions: int
    eligible_moving_blocks: int


def paired_moving_block_bootstrap(
    dates: np.ndarray,
    values: np.ndarray,
    *,
    block_days: int = BOOTSTRAP_BLOCK_DAYS,
    repetitions: int = BOOTSTRAP_REPETITIONS,
    seed: int = BOOTSTRAP_SEED,
    min_nonoverlapping_blocks: int = MIN_NONOVERLAPPING_BLOCKS,
) -> BootstrapResult:
    """Paired date-series bootstrap for a scalar row-wise difference.

    Values must already be the paired difference at each date. The bootstrap
    samples identical temporal blocks for the paired observations, never wraps
    the end of the sample to its beginning, and tests a positive mean.
    """
    if repetitions < 1:
        raise ValueError("repetitions must be positive")
    if min_nonoverlapping_blocks < 1:
        raise ValueError("min_nonoverlapping_blocks must be positive")
    date_values = pd.DatetimeIndex(pd.to_datetime(np.asarray(dates)))
    data = np.asarray(values, dtype=float)
    if date_values.ndim != 1 or data.ndim != 1 or len(date_values) != len(data):
        raise ValueError("dates and values must be one-dimensional and equally sized")
    valid = (~date_values.isna()) & np.isfinite(data)
    date_values = date_values[valid]
    data = data[valid]
    if len(data) < 2:
        return BootstrapResult("INSUFFICIENT", np.nan, np.nan, np.nan, 1.0, 0, 0)
    order = np.argsort(date_values.to_numpy(), kind="mergesort")
    date_values = date_values.take(order)
    data = data[order]
    if date_values.has_duplicates:
        raise ValueError("bootstrap input must contain one paired value per decision date")
    block_count = nonoverlapping_calendar_block_count(date_values.to_numpy(), block_days)
    blocks = _calendar_blocks(date_values.to_numpy(), block_days)
    if block_count < min_nonoverlapping_blocks or len(blocks) < 2:
        return BootstrapResult(
            "INSUFFICIENT", float(np.mean(data)), np.nan, np.nan, 1.0,
            0, int(len(blocks)),
        )

    rng = np.random.default_rng(seed)
    n = len(data)
    boot_means = np.empty(int(repetitions), dtype=float)
    centered_means = np.empty(int(repetitions), dtype=float)
    centered = data - float(np.mean(data))
    for rep in range(int(repetitions)):
        sampled: list[np.ndarray] = []
        total = 0
        while total < n:
            block = blocks[int(rng.integers(0, len(blocks)))]
            sampled.append(block)
            total += len(block)
        indices = np.concatenate(sampled)[:n]
        boot_means[rep] = float(np.mean(data[indices]))

        sampled = []
        total = 0
        while total < n:
            block = blocks[int(rng.integers(0, len(blocks)))]
            sampled.append(block)
            total += len(block)
        indices = np.concatenate(sampled)[:n]
        centered_means[rep] = float(np.mean(centered[indices]))

    estimate = float(np.mean(data))
    p_value = float((1 + np.count_nonzero(centered_means >= estimate)) / (repetitions + 1))
    lower, upper = np.quantile(boot_means, [0.025, 0.975], method="linear")
    return BootstrapResult(
        "OK", estimate, float(lower), float(upper), p_value,
        int(repetitions), int(len(blocks)),
    )


def exceedance_cluster_count(breach_flags: np.ndarray, horizon: int) -> int:
    """Cluster VaR breaches unless at least H usable non-breach origins separate them."""
    flags = np.asarray(breach_flags, dtype=bool)
    if horizon <= 0:
        raise ValueError("horizon must be positive")
    positions = np.flatnonzero(flags)
    if len(positions) == 0:
        return 0
    clusters = 1
    previous = int(positions[0])
    for current in positions[1:]:
        if int(current) - previous - 1 >= int(horizon):
            clusters += 1
        previous = int(current)
    return clusters


def _valid_forecasts(frame: pd.DataFrame) -> pd.Series:
    return (
        frame["status"].eq("OK")
        & np.isfinite(pd.to_numeric(frame["var_lower"], errors="coerce"))
    )


def _score_rows(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    result["actual_loss"] = -pd.to_numeric(result["target_return"], errors="coerce")
    result["var_loss"] = -pd.to_numeric(result["var_lower"], errors="coerce")
    result["es_loss"] = -pd.to_numeric(result["es_lower"], errors="coerce")
    result["pinball"] = pinball_loss(
        result["actual_loss"].to_numpy(float),
        result["var_loss"].to_numpy(float),
        TAU,
    )
    es_valid = (
        np.isfinite(result["es_loss"])
        & np.isfinite(result["var_loss"])
        & result["es_loss"].gt(0.0)
        & result["var_loss"].gt(0.0)
        & result["es_loss"].ge(result["var_loss"])
    )
    result["fz0"] = np.nan
    if es_valid.any():
        result.loc[es_valid, "fz0"] = fz0_score(
            result.loc[es_valid, "actual_loss"].to_numpy(float),
            result.loc[es_valid, "var_loss"].to_numpy(float),
            result.loc[es_valid, "es_loss"].to_numpy(float),
            ALPHA,
        )
    result["breach"] = result["actual_loss"] > result["var_loss"]
    return result


def _model_cell_metrics(cell: pd.DataFrame, admissible_n: int, horizon: int) -> dict[str, Any]:
    valid = cell.loc[_valid_forecasts(cell)].copy()
    valid = valid.loc[np.isfinite(valid["target_return"])]
    if valid.empty:
        return {
            "status": "NO_VALID_FORECASTS",
            "n_admissible": int(admissible_n),
            "n_valid": 0,
            "coverage": 0.0,
            "mean_pinball": np.nan,
            "mean_fz0": np.nan,
            "n_breaches": 0,
            "breach_rate": np.nan,
            "breach_clusters": 0,
        }
    scored = _score_rows(valid)
    breaches = scored["breach"].to_numpy(bool)
    coverage = float(len(scored) / admissible_n) if admissible_n else 0.0
    return {
        "status": "OK" if coverage >= MIN_FORECAST_COVERAGE else "PARTIAL",
        "n_admissible": int(admissible_n),
        "n_valid": int(len(scored)),
        "coverage": coverage,
        "mean_pinball": float(scored["pinball"].mean()),
        "mean_fz0": float(scored["fz0"].mean()) if scored["fz0"].notna().any() else np.nan,
        "n_breaches": int(breaches.sum()),
        "breach_rate": float(breaches.mean()),
        "breach_clusters": int(exceedance_cluster_count(breaches, horizon)),
    }


def evaluate_c4_oos(
    forecasts: pd.DataFrame,
    *,
    bootstrap_repetitions: int = BOOTSTRAP_REPETITIONS,
    bootstrap_seed: int = BOOTSTRAP_SEED,
) -> dict[str, Any]:
    """Evaluate the fixed C4.4 model/comparison/calibration families. No model fitting."""
    required = {
        "decision_date", "instrument_id", "horizon", "model", "status",
        "var_lower", "es_lower", "target_return",
    }
    missing = required.difference(forecasts.columns)
    if missing:
        raise KeyError(f"C4.4 forecast panel missing columns: {sorted(missing)}")
    frame = forecasts.copy()
    frame["decision_date"] = pd.to_datetime(frame["decision_date"])
    frame["target_return"] = pd.to_numeric(frame["target_return"], errors="coerce")
    frame["var_lower"] = pd.to_numeric(frame["var_lower"], errors="coerce")
    frame["es_lower"] = pd.to_numeric(frame["es_lower"], errors="coerce")
    if frame.duplicated(["decision_date", "instrument_id", "horizon", "model"]).any():
        raise ValueError("C4.4 input contains duplicate date/instrument/horizon/model keys")
    unknown = set(frame["instrument_id"].dropna()) - set(ASSET_IDS)
    if unknown:
        raise ValueError(f"C4.4 input contains instruments outside fixed registry: {sorted(unknown)}")
    unknown_models = set(frame["model"].dropna()) - set(MODEL_IDS)
    if unknown_models:
        raise ValueError(f"C4.4 input contains unknown model IDs: {sorted(unknown_models)}")
    unknown_horizons = set(frame["horizon"].dropna()) - set(HORIZONS)
    if unknown_horizons:
        raise ValueError(f"C4.4 input contains horizons outside the frozen H5/H20 set: {sorted(unknown_horizons)}")

    comparison_rows: list[dict] = []
    calibration_rows: list[dict] = []
    model_rows: list[dict] = []
    for iid in ASSET_IDS:
        for horizon in HORIZONS:
            cell = frame.loc[
                frame["instrument_id"].eq(iid) & frame["horizon"].eq(horizon)
            ].copy()
            target_rows = cell.drop_duplicates("decision_date")
            target_rows = target_rows.loc[np.isfinite(target_rows["target_return"])]
            admissible_n = int(len(target_rows))
            target_dates = target_rows["decision_date"].to_numpy()
            temporal_blocks = nonoverlapping_calendar_block_count(target_dates) if admissible_n else 0

            model_cells: dict[str, pd.DataFrame] = {}
            metrics: dict[str, dict] = {}
            for model in MODEL_IDS:
                model_cell = cell.loc[cell["model"].eq(model)].copy()
                model_cells[model] = model_cell
                metrics[model] = _model_cell_metrics(model_cell, admissible_n, horizon)
                model_rows.append({
                    "instrument_id": iid,
                    "horizon": int(horizon),
                    "model": model,
                    **metrics[model],
                    "nonoverlapping_40d_blocks": int(temporal_blocks),
                })

            # Fixed 60-check calibration family: three challengers × ten assets × two horizons.
            for model in CHALLENGERS:
                model_cell = model_cells[model]
                valid = model_cell.loc[_valid_forecasts(model_cell)].copy()
                valid = valid.loc[np.isfinite(valid["target_return"])]
                if len(valid):
                    scored = _score_rows(valid)
                    indicator = scored["breach"].to_numpy(float)
                    rate = float(indicator.mean())
                    calibration_support_precheck = (
                        metrics[model]["coverage"] >= MIN_FORECAST_COVERAGE
                        and metrics[model]["n_breaches"] >= MIN_OOS_EXCEEDANCES
                        and temporal_blocks >= MIN_NONOVERLAPPING_BLOCKS
                    )
                    if calibration_support_precheck:
                        calibration = paired_moving_block_bootstrap(
                            scored["decision_date"].to_numpy(),
                            indicator - ALPHA,
                            repetitions=bootstrap_repetitions,
                            seed=bootstrap_seed,
                        )
                        calibration_status = calibration.status
                        lower_rate = float(ALPHA + calibration.ci_lower) if calibration.status == "OK" else np.nan
                        upper_rate = float(ALPHA + calibration.ci_upper) if calibration.status == "OK" else np.nan
                        p_value = calibration.p_one_sided if calibration.status == "OK" else 1.0
                    else:
                        calibration = None
                        calibration_status = "INSUFFICIENT"
                        lower_rate = upper_rate = np.nan
                        p_value = 1.0
                else:
                    rate = lower_rate = upper_rate = np.nan
                    calibration_status = "INSUFFICIENT"
                    p_value = 1.0
                    calibration = None
                calibration_support_ok = (
                    calibration_status == "OK"
                    and metrics[model]["coverage"] >= MIN_FORECAST_COVERAGE
                    and metrics[model]["n_breaches"] >= MIN_OOS_EXCEEDANCES
                    and temporal_blocks >= MIN_NONOVERLAPPING_BLOCKS
                )
                if not calibration_support_ok:
                    calibration_status = "INSUFFICIENT"
                    p_value = 1.0
                calibration_rows.append({
                    "instrument_id": iid,
                    "horizon": int(horizon),
                    "model": model,
                    "status": calibration_status,
                    "n_valid": int(len(valid)),
                    "n_breaches": int((valid["target_return"].mul(-1) > valid["var_lower"].mul(-1)).sum()) if len(valid) else 0,
                    "breach_rate": rate,
                    "ci_lower": lower_rate,
                    "ci_upper": upper_rate,
                    "p_one_sided_raw": float(p_value),
                    "p_holm": 1.0,
                    "underestimation_confirmed": False,
                    "bootstrap_repetitions": int(bootstrap_repetitions)
                    if calibration is not None and calibration.status == "OK" else 0,
                })

            # Fixed 120 paired comparison family: three challengers × two baselines × ten × two.
            for challenger in CHALLENGERS:
                for baseline in BASELINES:
                    left = model_cells[baseline].loc[
                        _valid_forecasts(model_cells[baseline]),
                        ["decision_date", "var_lower", "es_lower", "target_return"],
                    ].rename(columns={
                        "var_lower": "var_baseline",
                        "es_lower": "es_baseline",
                        "target_return": "target_baseline",
                    })
                    right = model_cells[challenger].loc[
                        _valid_forecasts(model_cells[challenger]),
                        ["decision_date", "var_lower", "es_lower", "target_return"],
                    ].rename(columns={
                        "var_lower": "var_challenger",
                        "es_lower": "es_challenger",
                        "target_return": "target_challenger",
                    })
                    paired = left.merge(right, on="decision_date", how="inner", validate="one_to_one")
                    baseline_target_finite = np.isfinite(paired["target_baseline"])
                    challenger_target_finite = np.isfinite(paired["target_challenger"])
                    if not np.array_equal(baseline_target_finite, challenger_target_finite):
                        raise ValueError(
                            f"mismatched target availability in paired comparison: {iid} H{horizon} "
                            f"{challenger} vs {baseline}"
                        )
                    both_targets_finite = baseline_target_finite & challenger_target_finite
                    if (
                        both_targets_finite.any()
                        and not np.isclose(
                            paired.loc[both_targets_finite, "target_baseline"],
                            paired.loc[both_targets_finite, "target_challenger"],
                            rtol=0.0,
                            atol=1e-12,
                        ).all()
                    ):
                        raise ValueError(
                            f"mismatched realized targets in paired comparison: {iid} H{horizon} "
                            f"{challenger} vs {baseline}"
                        )
                    paired = paired.loc[both_targets_finite].sort_values("decision_date")
                    if len(paired):
                        loss_base = pinball_loss(
                            -paired["target_baseline"].to_numpy(float),
                            -paired["var_baseline"].to_numpy(float),
                            TAU,
                        )
                        loss_challenger = pinball_loss(
                            -paired["target_challenger"].to_numpy(float),
                            -paired["var_challenger"].to_numpy(float),
                            TAU,
                        )
                        improvement = loss_base - loss_challenger
                        base_score = float(np.mean(loss_base))
                        challenger_score = float(np.mean(loss_challenger))
                        relative = (
                            float((base_score - challenger_score) / base_score)
                            if base_score > 0 else np.nan
                        )
                        pre_base_breaches = int(
                            ((-paired["target_baseline"]) > (-paired["var_baseline"])).sum()
                        )
                        pre_challenger_flags = (
                            (-paired["target_challenger"]) > (-paired["var_challenger"])
                        ).to_numpy(bool)
                        pre_challenger_breaches = int(pre_challenger_flags.sum())
                        pre_challenger_clusters = int(exceedance_cluster_count(pre_challenger_flags, horizon))
                        pre_paired_coverage = float(len(paired) / admissible_n) if admissible_n else 0.0
                        bootstrap_support_precheck = (
                            metrics[baseline]["coverage"] >= MIN_FORECAST_COVERAGE
                            and metrics[challenger]["coverage"] >= MIN_FORECAST_COVERAGE
                            and pre_paired_coverage >= MIN_FORECAST_COVERAGE
                            and pre_base_breaches >= MIN_OOS_EXCEEDANCES
                            and pre_challenger_breaches >= MIN_OOS_EXCEEDANCES
                            and temporal_blocks >= MIN_NONOVERLAPPING_BLOCKS
                            and (challenger != "POT_GPD" or pre_challenger_clusters >= MIN_POT_EXCEEDANCE_CLUSTERS)
                        )
                        if bootstrap_support_precheck:
                            boot = paired_moving_block_bootstrap(
                                paired["decision_date"].to_numpy(),
                                improvement,
                                repetitions=bootstrap_repetitions,
                                seed=bootstrap_seed,
                            )
                        else:
                            boot = BootstrapResult(
                                "INSUFFICIENT", float(np.mean(improvement)),
                                np.nan, np.nan, 1.0, 0, 0,
                            )
                        p_raw = boot.p_one_sided if boot.status == "OK" else 1.0
                        ci_low, ci_high = boot.ci_lower, boot.ci_upper
                        fz_valid = (
                            np.isfinite(paired["es_baseline"])
                            & np.isfinite(paired["es_challenger"])
                        )
                        if fz_valid.any():
                            y = -paired.loc[fz_valid, "target_baseline"].to_numpy(float)
                            vb = -paired.loc[fz_valid, "var_baseline"].to_numpy(float)
                            eb = -paired.loc[fz_valid, "es_baseline"].to_numpy(float)
                            vc = -paired.loc[fz_valid, "var_challenger"].to_numpy(float)
                            ec = -paired.loc[fz_valid, "es_challenger"].to_numpy(float)
                            try:
                                fz_base = float(np.mean(fz0_score(y, vb, eb)))
                                fz_challenger = float(np.mean(fz0_score(y, vc, ec)))
                            except ValueError:
                                fz_base = fz_challenger = np.nan
                        else:
                            fz_base = fz_challenger = np.nan
                    else:
                        base_score = challenger_score = relative = np.nan
                        ci_low = ci_high = np.nan
                        p_raw = 1.0
                        fz_base = fz_challenger = np.nan
                        boot = BootstrapResult("INSUFFICIENT", np.nan, np.nan, np.nan, 1.0, 0, 0)

                    base_metric = metrics[baseline]
                    challenger_metric = metrics[challenger]
                    paired_coverage = float(len(paired) / admissible_n) if admissible_n else 0.0
                    if len(paired):
                        paired_base_breaches = int(
                            ((-paired["target_baseline"]) > (-paired["var_baseline"])).sum()
                        )
                        paired_challenger_breaches = int(
                            ((-paired["target_challenger"]) > (-paired["var_challenger"])).sum()
                        )
                        paired_challenger_clusters = int(exceedance_cluster_count(
                            ((-paired["target_challenger"]) > (-paired["var_challenger"])).to_numpy(bool),
                            horizon,
                        ))
                    else:
                        paired_base_breaches = 0
                        paired_challenger_breaches = 0
                        paired_challenger_clusters = 0
                    support_ok = (
                        base_metric["coverage"] >= MIN_FORECAST_COVERAGE
                        and challenger_metric["coverage"] >= MIN_FORECAST_COVERAGE
                        and paired_coverage >= MIN_FORECAST_COVERAGE
                        and paired_base_breaches >= MIN_OOS_EXCEEDANCES
                        and paired_challenger_breaches >= MIN_OOS_EXCEEDANCES
                        and temporal_blocks >= MIN_NONOVERLAPPING_BLOCKS
                        and boot.status == "OK"
                        and (
                            challenger != "POT_GPD"
                            or paired_challenger_clusters >= MIN_POT_EXCEEDANCE_CLUSTERS
                        )
                    )
                    if not support_ok:
                        p_raw = 1.0
                    comparison_rows.append({
                        "instrument_id": iid,
                        "horizon": int(horizon),
                        "challenger": challenger,
                        "baseline": baseline,
                        "n_paired": int(len(paired)),
                        "baseline_pinball": base_score,
                        "challenger_pinball": challenger_score,
                        "relative_improvement": relative,
                        "absolute_improvement": float(base_score - challenger_score) if np.isfinite(base_score) and np.isfinite(challenger_score) else np.nan,
                        "bootstrap_status": boot.status,
                        "bootstrap_ci_lower": ci_low,
                        "bootstrap_ci_upper": ci_high,
                        "p_one_sided_raw": float(p_raw),
                        "p_holm": 1.0,
                        "baseline_fz0": fz_base,
                        "challenger_fz0": fz_challenger,
                        "baseline_coverage": float(base_metric["coverage"]),
                        "challenger_coverage": float(challenger_metric["coverage"]),
                        "paired_coverage": paired_coverage,
                        "paired_baseline_breaches": paired_base_breaches,
                        "paired_challenger_breaches": paired_challenger_breaches,
                        "paired_challenger_breach_clusters": paired_challenger_clusters,
                        "challenger_breaches": int(challenger_metric["n_breaches"]),
                        "challenger_breach_clusters": int(challenger_metric["breach_clusters"]),
                        "nonoverlapping_40d_blocks": int(temporal_blocks),
                        "support_ok": bool(support_ok),
                    })

    comparisons = pd.DataFrame(comparison_rows)
    calibration = pd.DataFrame(calibration_rows)
    if len(comparisons) != 120 or len(calibration) != 60:
        raise RuntimeError(
            f"fixed C4.4 families malformed: comparisons={len(comparisons)}, calibration={len(calibration)}"
        )
    comparisons["p_holm"] = holm_adjust(comparisons["p_one_sided_raw"].to_numpy())
    calibration["p_holm"] = holm_adjust(calibration["p_one_sided_raw"].to_numpy())
    calibration["underestimation_confirmed"] = (
        calibration["status"].eq("OK")
        & calibration["p_holm"].lt(0.05)
        & calibration["breach_rate"].gt(ALPHA)
    )

    verdict_rows: list[dict] = []
    for iid in ASSET_IDS:
        for horizon in HORIZONS:
            for challenger in CHALLENGERS:
                pair_rows = comparisons.loc[
                    comparisons["instrument_id"].eq(iid)
                    & comparisons["horizon"].eq(horizon)
                    & comparisons["challenger"].eq(challenger)
                ]
                cal = calibration.loc[
                    calibration["instrument_id"].eq(iid)
                    & calibration["horizon"].eq(horizon)
                    & calibration["model"].eq(challenger)
                ].iloc[0]
                support_ok = bool(pair_rows["support_ok"].all())
                calibration_failed = bool(cal["underestimation_confirmed"])
                calibration_insufficient = cal["status"] != "OK"
                if not support_ok or calibration_insufficient:
                    verdict = "INSUFFICIENT"
                elif calibration_failed:
                    verdict = "KILLED"
                else:
                    survived = (
                        pair_rows["relative_improvement"].ge(0.01).all()
                        and pair_rows["bootstrap_ci_lower"].gt(0.0).all()
                        and pair_rows["p_holm"].lt(0.05).all()
                    )
                    verdict = "SURVIVED" if survived else "KILLED"
                verdict_rows.append({
                    "instrument_id": iid,
                    "horizon": int(horizon),
                    "model": challenger,
                    "verdict": verdict,
                    "both_baselines_passed": bool(
                        pair_rows["relative_improvement"].ge(0.01).all()
                        and pair_rows["bootstrap_ci_lower"].gt(0.0).all()
                        and pair_rows["p_holm"].lt(0.05).all()
                    ),
                    "support_ok": support_ok,
                    "calibration_status": cal["status"],
                    "calibration_holm_p": float(cal["p_holm"]),
                    "underestimation_confirmed": calibration_failed,
                })

    return {
        "protocol": {
            "comparison_family_size": 120,
            "calibration_family_size": 60,
            "var_tail_alpha": ALPHA,
            "pinball_tau": TAU,
            "calibration_nominal_breach_rate": ALPHA,
            "bootstrap_ci_level": 0.95,
            "bootstrap_block_days": BOOTSTRAP_BLOCK_DAYS,
            "bootstrap_repetitions": int(bootstrap_repetitions),
            "bootstrap_seed": int(bootstrap_seed),
            "holm_fwer": 0.05,
            "minimum_relative_improvement": 0.01,
            "minimum_coverage": MIN_FORECAST_COVERAGE,
            "minimum_oos_breaches": MIN_OOS_EXCEEDANCES,
            "minimum_nonoverlapping_blocks": MIN_NONOVERLAPPING_BLOCKS,
            "minimum_pot_breach_clusters": MIN_POT_EXCEEDANCE_CLUSTERS,
        },
        "model_metrics": pd.DataFrame(model_rows),
        "comparisons": comparisons,
        "calibration": calibration,
        "verdicts": pd.DataFrame(verdict_rows),
    }
