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


def build_incremental_hmm_design(frame: pd.DataFrame, k: int,
                                 hmm_posterior: np.ndarray) -> pd.DataFrame:
    """Compose the EDA baseline with K-1 HMM posterior coordinates for future HMM tests."""
    baseline = build_eda_design_matrix(frame, k)
    posterior = np.asarray(hmm_posterior, dtype=float)
    if posterior.ndim != 2 or posterior.shape != (len(frame), k):
        raise ValueError("HMM posterior must have shape (n_rows, K)")
    valid = np.isfinite(posterior).all(axis=1)
    if valid.any():
        if (posterior[valid] < 0.0).any() or (posterior[valid] > 1.0).any():
            raise ValueError("HMM posterior values must lie in [0, 1]")
        if not np.allclose(posterior[valid].sum(axis=1), 1.0, atol=1e-8, rtol=0.0):
            raise ValueError("HMM posterior rows must sum to one")
    out = baseline.drop(columns=["design_available"]).copy()
    for state in range(k - 1):
        out[f"hmm__posterior_state_{state}"] = posterior[:, state]
    out["design_available"] = baseline["design_available"].to_numpy() & valid
    out.loc[~out["design_available"], out.columns.difference(["design_available"])] = np.nan
    return out
