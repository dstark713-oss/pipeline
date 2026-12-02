"""Point-in-time activity surprise and formation controls."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import ACTIVITY_MAD_SCALE, ACTIVITY_MIN_OBSERVATIONS, ACTIVITY_WINDOW, LIQUIDITY_MIN_OBSERVATIONS, LIQUIDITY_WINDOW, PAST_RETURN_WINDOWS, RV_WINDOW


def _rolling_mad(values: np.ndarray) -> float:
    median = float(np.median(values))
    return float(np.median(np.abs(values - median)))


def build_activity_surprise(value: pd.DataFrame) -> pd.DataFrame:
    """Robust log-VALUE surprise; the trailing reference excludes the current date."""
    log_value = np.log(value.where(value > 0))
    median = log_value.rolling(ACTIVITY_WINDOW, min_periods=ACTIVITY_MIN_OBSERVATIONS).median().shift(1)
    mad = log_value.rolling(ACTIVITY_WINDOW, min_periods=ACTIVITY_MIN_OBSERVATIONS).apply(_rolling_mad, raw=True).shift(1)
    scale = ACTIVITY_MAD_SCALE * mad
    surprise = (log_value - median) / scale
    return surprise.where(scale.gt(0) & np.isfinite(scale)).replace([np.inf, -np.inf], np.nan)


def build_formation_features(returns: pd.DataFrame, value: pd.DataFrame) -> dict[str, pd.DataFrame]:
    features = {}
    for window in PAST_RETURN_WINDOWS:
        features[f"past_return_{window}"] = returns.rolling(window, min_periods=window).sum()
    features["rv60"] = np.sqrt(returns.pow(2).rolling(RV_WINDOW, min_periods=RV_WINDOW).sum())
    mean_value = value.rolling(LIQUIDITY_WINDOW, min_periods=LIQUIDITY_MIN_OBSERVATIONS).mean().shift(1)
    features["log_mean_value_60"] = np.log(mean_value.where(mean_value > 0))
    features["activity_surprise"] = build_activity_surprise(value)
    return features
