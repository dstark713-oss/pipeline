from __future__ import annotations

import numpy as np

FEATURE_NAME = "linreg_slope_60"
WINDOW = 60


def feature_value(
    closes: np.ndarray, segments: np.ndarray, prior_index: int
) -> float:
    """OLS slope of log close against integer time over 60 prior closes."""
    start = prior_index - WINDOW + 1
    if start < 0:
        return np.nan
    prices = np.asarray(closes[start : prior_index + 1], dtype=float)
    segment_ids = np.asarray(segments[start : prior_index + 1])
    if (
        len(prices) != WINDOW
        or not np.isfinite(prices).all()
        or np.any(prices <= 0)
        or len(np.unique(segment_ids)) != 1
    ):
        return np.nan
    log_prices = np.log(prices)
    time_index = np.arange(WINDOW, dtype=float)
    centered_time = time_index - time_index.mean()
    centered_price = log_prices - log_prices.mean()
    denominator = float(np.dot(centered_time, centered_time))
    if denominator <= 0:
        return np.nan
    return float(np.dot(centered_time, centered_price) / denominator)
