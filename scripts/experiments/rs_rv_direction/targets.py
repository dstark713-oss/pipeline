from __future__ import annotations

import numpy as np
import pandas as pd


def realized_volatility(returns: pd.DataFrame, window: int = 60) -> pd.DataFrame:
    """Annualized root-sum-square of adjacent daily log returns."""
    return np.sqrt(returns.pow(2).rolling(window, min_periods=window).sum() * 252.0)


def build_targets(returns: pd.DataFrame, window: int = 60) -> pd.DataFrame:
    """At t, compare trailing RV ending t with forward RV over t+1..t+window."""
    current = realized_volatility(returns, window)
    future = np.sqrt(
        returns.shift(-1).iloc[::-1].pow(2).rolling(window, min_periods=window).sum().iloc[::-1]
        * 252.0
    )
    ratio = np.log(future / current.where(current > 0))
    labels = (ratio > 0).astype("float")
    labels = labels.where(ratio.notna() & np.isfinite(ratio))
    rows = []
    for date in returns.index:
        for ticker in returns.columns:
            y = ratio.at[date, ticker]
            label = labels.at[date, ticker]
            if pd.notna(y) and np.isfinite(y) and pd.notna(label):
                rows.append({"date": date, "secid": str(ticker), "target_log_rv_ratio": float(y), "label_up": int(label)})
    return pd.DataFrame(rows)
