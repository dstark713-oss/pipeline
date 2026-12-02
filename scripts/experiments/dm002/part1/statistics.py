"""Calendar-aware inference and deterministic cross-sectional statistics."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr

from .config import MIN_HAC_VALID_DATES, MIN_IC_COHORT, MIN_QUINTILE_COHORT, MIN_REGRESSION_COHORT


PREDICTORS = [
    "activity_surprise", "past_rr_20", "past_rr_60", "past_rr_120",
    "past_rr_240", "rv60", "log_mean_value_60",
]


def hac_mean(values: np.ndarray, max_lag: int) -> dict:
    """Newey-West inference on a calendar-indexed series; NaN dates are not compressed."""
    x = np.asarray(values, dtype=np.float64)
    valid = np.isfinite(x)
    n_valid = int(valid.sum())
    if n_valid < MIN_HAC_VALID_DATES:
        return {"n": n_valid, "mean": float(np.nanmean(x)) if n_valid else np.nan,
                "se": np.nan, "t_stat": np.nan, "p_value": np.nan}

    mean = float(np.nanmean(x))
    centered = np.where(valid, x - mean, 0.0)
    long_run_variance = float(np.dot(centered, centered))
    lag_limit = min(int(max_lag), len(x) - 1)
    for lag in range(1, lag_limit + 1):
        covariance_sum = float(np.dot(centered[lag:], centered[:-lag]))
        long_run_variance += 2.0 * (1.0 - lag / (lag_limit + 1.0)) * covariance_sum

    standard_error = float(np.sqrt(max(long_run_variance, 0.0)) / n_valid)
    if not np.isfinite(standard_error) or standard_error <= 0:
        return {"n": n_valid, "mean": mean, "se": standard_error,
                "t_stat": np.nan, "p_value": np.nan}
    statistic = mean / standard_error
    return {"n": n_valid, "mean": mean, "se": standard_error,
            "t_stat": float(statistic),
            "p_value": float(2.0 * norm.sf(abs(statistic)))}


def benjamini_hochberg(values: pd.Series) -> pd.Series:
    p_values = pd.to_numeric(values, errors="coerce")
    result = pd.Series(np.nan, index=p_values.index, dtype="float64")
    valid = p_values.dropna()
    if valid.empty:
        return result
    ordered = valid.sort_values()
    count = len(ordered)
    adjusted = ordered.to_numpy() * count / np.arange(1, count + 1)
    adjusted = np.minimum.accumulate(adjusted[::-1])[::-1]
    result.loc[ordered.index] = np.minimum(adjusted, 1.0)
    return result


def deterministic_quintiles(scores: np.ndarray, secids: np.ndarray) -> np.ndarray:
    order = np.lexsort((secids.astype(str), scores))
    labels = np.empty(len(scores), dtype=np.int8)
    labels[order] = np.minimum(np.arange(len(scores)) * 5 // len(scores) + 1, 5)
    return labels


def cross_sectional_regression(frame: pd.DataFrame) -> dict:
    clean = frame.dropna(subset=[*PREDICTORS, "future_relative_return"]).copy()
    n = len(clean)
    empty_coefficients = {name: np.nan for name in ["intercept", *PREDICTORS]}
    if n < MIN_REGRESSION_COHORT:
        return {"n": n, "coefficients": empty_coefficients,
                "valid": False, "reason": "small_cross_section"}

    matrix_columns = []
    for column in PREDICTORS:
        values = clean[column].to_numpy(dtype=np.float64)
        scale = float(np.std(values, ddof=0))
        if not np.isfinite(scale) or scale <= 0:
            return {"n": n, "coefficients": empty_coefficients,
                    "valid": False, "reason": f"zero_variance:{column}"}
        matrix_columns.append((values - float(np.mean(values))) / scale)

    design = np.column_stack([np.ones(n), *matrix_columns])
    target = clean["future_relative_return"].to_numpy(dtype=np.float64)
    if np.linalg.matrix_rank(design) < design.shape[1]:
        return {"n": n, "coefficients": empty_coefficients,
                "valid": False, "reason": "rank_deficient"}

    coefficients, _, _, _ = np.linalg.lstsq(design, target, rcond=None)
    names = ["intercept", *PREDICTORS]
    return {
        "n": n,
        "coefficients": {name: float(value) for name, value in zip(names, coefficients)},
        "valid": True,
        "reason": "",
    }


def daily_cross_section(date, members, features, future):
    raw = pd.DataFrame(index=pd.Index(members, name="secid"))
    source_columns = [
        "activity_surprise", "past_return_20", "past_return_60",
        "past_return_120", "past_return_240", "rv60", "log_mean_value_60",
    ]
    for column in source_columns:
        raw[column] = features[column].loc[date, members].astype(float)

    # The signal cohort is defined by the primary activity feature, not by controls.
    signal = raw.dropna(subset=["activity_surprise"]).copy()
    for window in (20, 60, 120, 240):
        column = f"past_return_{window}"
        available = signal[column].dropna()
        signal[f"past_rr_{window}"] = (
            signal[column] - float(available.median()) if not available.empty else np.nan
        )

    future_values = future.loc[date, signal.index].astype(float).replace(
        [np.inf, -np.inf], np.nan
    )
    matched = future_values.dropna()
    n_signal, n_future = len(signal), len(matched)
    coverage = n_future / n_signal if n_signal else np.nan
    future_median = float(matched.median()) if n_future else np.nan
    future_relative = matched - future_median if n_future else pd.Series(dtype="float64")

    ic = np.nan
    if n_future >= MIN_IC_COHORT:
        estimate = spearmanr(
            signal.loc[matched.index, "activity_surprise"].to_numpy(dtype=float),
            future_relative.to_numpy(dtype=float),
        ).statistic
        ic = float(estimate) if np.isfinite(estimate) else np.nan

    q5_q1 = np.nan
    quintile_means = {}
    if n_signal >= MIN_QUINTILE_COHORT:
        labels = deterministic_quintiles(
            signal["activity_surprise"].to_numpy(dtype=float),
            signal.index.to_numpy(dtype=str),
        )
        signal["activity_quintile"] = labels
        observed_labels = signal.loc[matched.index, "activity_quintile"]
        for quintile in range(1, 6):
            names = observed_labels.index[observed_labels.eq(quintile)]
            values = future_relative.reindex(names).dropna()
            quintile_means[f"Q{quintile}"] = float(values.mean()) if len(values) else np.nan
        if np.isfinite(quintile_means.get("Q1", np.nan)) and np.isfinite(quintile_means.get("Q5", np.nan)):
            q5_q1 = quintile_means["Q5"] - quintile_means["Q1"]

    complete_case = signal.dropna(subset=PREDICTORS).copy()
    regression_outcomes = future_relative.reindex(complete_case.index)
    regression_frame = complete_case.copy()
    regression_frame["future_relative_return"] = regression_outcomes
    regression = cross_sectional_regression(regression_frame)

    metrics = {
        "tradedate": date, "n_signal": n_signal, "n_future": n_future,
        "coverage": coverage, "rank_ic": ic, "q5_q1": q5_q1,
    }
    metrics.update({f"mean_future_{key.lower()}": value for key, value in quintile_means.items()})
    regression_row = {
        "tradedate": date, "n_regression": regression["n"],
        "regression_valid": regression["valid"],
        "regression_reason": regression["reason"],
        **regression["coefficients"],
    }
    return metrics, regression_row
