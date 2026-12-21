from __future__ import annotations

import numpy as np
import pandas as pd

from .data import TARGET_IDS


def membership_columns(k: int) -> list[str]:
    if k == 2:
        categories = ("high",)
    elif k == 3:
        categories = ("mid", "high")
    else:
        raise ValueError("Only K=2 and K=3 are registered")
    return [f"{iid}__K{k}__w_{category}" for iid in TARGET_IDS for category in categories]


def build_eda_design_matrix(frame: pd.DataFrame, k: int) -> pd.DataFrame:
    """Fixed additive source-membership coordinates; no hard labels or interactions."""
    columns = membership_columns(k)
    missing = set(columns).difference(frame.columns)
    if missing:
        raise ValueError(f"Membership frame missing design columns: {sorted(missing)}")
    out = frame[columns].apply(pd.to_numeric, errors="coerce").copy()
    out.columns = [f"src__{column}" for column in columns]
    values = out.to_numpy(dtype=float)
    available = np.isfinite(values).all(axis=1)
    if available.any():
        if (values[available] < -1e-10).any() or (values[available] > 1 + 1e-10).any():
            raise ValueError("Design membership values must lie in [0, 1]")
    out["design_available"] = available
    return out


def design_feature_names(k: int) -> list[str]:
    return [f"src__{column}" for column in membership_columns(k)]
