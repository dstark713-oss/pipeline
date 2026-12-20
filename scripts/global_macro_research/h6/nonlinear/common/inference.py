from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import t as student_t

FAMILY_SIZE = 124
ALPHA = 0.05


def hac_mean_test(values, max_lag: int) -> dict:
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < max(30, max_lag + 5):
        return {"n": n, "mean_effect": float(np.mean(x)) if n else np.nan,
                "hac_se": np.nan, "t_stat": np.nan, "p_value": 1.0,
                "status": "INSUFFICIENT_SUPPORT"}
    mean = float(np.mean(x))
    centered = x - mean
    gamma0 = float(np.dot(centered, centered) / n)
    long_run = gamma0
    lag_limit = min(int(max_lag), n - 1)
    for lag in range(1, lag_limit + 1):
        gamma = float(np.dot(centered[lag:], centered[:-lag]) / n)
        weight = 1.0 - lag / (lag_limit + 1.0)
        long_run += 2.0 * weight * gamma
    variance = max(long_run, 0.0) / n
    se = float(np.sqrt(variance))
    if not np.isfinite(se) or se <= 0:
        p = 1.0 if mean <= 0 else 0.0
        stat = np.inf if mean > 0 else 0.0
    else:
        stat = mean / se
        p = float(student_t.sf(stat, df=n - 1))
    return {"n": n, "mean_effect": mean, "hac_se": se,
            "t_stat": float(stat), "p_value": p, "status": "OK"}


def holm_adjust(p_values: list[float]) -> list[float]:
    p = np.asarray(p_values, dtype=float)
    p = np.where(np.isfinite(p), np.clip(p, 0.0, 1.0), 1.0)
    order = np.argsort(p)
    adjusted = np.ones(len(p), dtype=float)
    running = 0.0
    m = len(p)
    for rank, idx in enumerate(order):
        value = min(1.0, (m - rank) * p[idx])
        running = max(running, value)
        adjusted[idx] = running
    return adjusted.tolist()


def apply_fixed_holm(rows: pd.DataFrame) -> pd.DataFrame:
    result = rows.copy()
    if len(result) != FAMILY_SIZE:
        raise AssertionError(f"Expected fixed inference family of {FAMILY_SIZE}, got {len(result)}")
    result["p_holm"] = holm_adjust(result.p_value.fillna(1.0).tolist())
    result["significant_holm_05"] = result.p_holm.lt(ALPHA)
    return result
