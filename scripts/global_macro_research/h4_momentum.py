from __future__ import annotations

import numpy as np

FEATURE_NAME = "momentum_20"
WINDOW = 20


def feature_value(returns: np.ndarray, prior_index: int) -> float:
    """Trailing 20-observation cumulative log return, available strictly before decision."""
    start = prior_index - WINDOW + 1
    if start < 1:
        return np.nan
    values = np.asarray(returns[start : prior_index + 1], dtype=float)
    if len(values) != WINDOW or not np.isfinite(values).all():
        return np.nan
    return float(values.sum())
