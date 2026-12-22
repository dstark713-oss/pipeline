from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA

from .coordinates import MACRO_FEATURES, fit_robust_scaler, transform_block_coordinates
from .data import TARGET_IDS


HMM_B_COLUMNS = tuple(
    f"{iid}__{name}"
    for iid in TARGET_IDS
    for name in ("tail_scale_63", "abs_return_persistence_126")
)


@dataclass
class FoldTransform:
    branch: str
    columns: list[str]
    medians: np.ndarray
    scales: np.ndarray
    pca: PCA | None
    output_columns: list[str]
    m0_scaler: Any | None = None


def _fit_robust_matrix(frame: pd.DataFrame, columns: list[str]):
    x = frame[columns].to_numpy(dtype=float)
    medians = np.nanmedian(x, axis=0)
    q25 = np.nanquantile(x, 0.25, axis=0)
    q75 = np.nanquantile(x, 0.75, axis=0)
    scales = q75 - q25
    valid = np.isfinite(medians) & np.isfinite(scales) & (scales > 0)
    if not valid.all():
        raise ValueError(
            f"Invalid train-only robust scale coordinates: {np.flatnonzero(~valid).tolist()}"
        )
    return medians, scales


def fit_hmm_a(train_raw: pd.DataFrame, *, fixed_components: int | None = None):
    """Reuse the approved M0 coordinate builder and fit PCA on train rows only.

    ``fixed_components`` is an M3-only pre-OOS design option. The default
    preserves the original HMM-A 90%-variance selection rule.
    """
    scaler = fit_robust_scaler(train_raw)
    scaled = transform_block_coordinates(train_raw, scaler)
    block_and_pair_columns = [
        column for column in scaled.columns
        if column.startswith(("block__", "pair__", "cross_block_"))
    ]
    macro_z_columns = [f"z__{name}" for name in MACRO_FEATURES]
    columns = block_and_pair_columns + macro_z_columns
    x = scaled[columns].to_numpy(dtype=float)
    valid = scaled["complete_model_input"].to_numpy(dtype=bool) & np.isfinite(x).all(axis=1)
    n_valid = int(valid.sum())
    if n_valid < 2:
        raise ValueError("Insufficient complete M0 coordinate rows for PCA")
    max_components = min(8, x.shape[1], n_valid)
    if fixed_components is None:
        probe = PCA(n_components=max_components, svd_solver="full")
        probe.fit(x[valid])
        cumulative = np.cumsum(probe.explained_variance_ratio_)
        n_components = min(int(np.searchsorted(cumulative, 0.90) + 1), 8, max_components)
    else:
        n_components = int(fixed_components)
        if n_components < 1 or n_components > max_components:
            raise ValueError(
                f"Cannot fit fixed PCA dimension {n_components}; "
                f"available train rank is at most {max_components}"
            )
        centered = x[valid] - np.mean(x[valid], axis=0)
        effective_rank = int(np.linalg.matrix_rank(centered))
        if effective_rank < n_components:
            raise ValueError(
                f"Cannot fit fixed PCA dimension {n_components}; "
                f"effective train coordinate rank is {effective_rank}"
            )
    pca = PCA(n_components=n_components, svd_solver="full")
    pca.fit(x[valid])
    transform = FoldTransform(
        branch="HMM-A",
        columns=columns,
        medians=np.array([], dtype=float),
        scales=np.array([], dtype=float),
        pca=pca,
        output_columns=[f"PC{i + 1}" for i in range(n_components)],
        m0_scaler=scaler,
    )
    return transform, transform_hmm_a(scaled, transform)


def transform_hmm_a(scaled_frame: pd.DataFrame, transform: FoldTransform):
    x = scaled_frame[transform.columns].to_numpy(dtype=float)
    out = np.full((len(x), len(transform.output_columns)), np.nan, dtype=float)
    valid = np.isfinite(x).all(axis=1)
    if valid.any():
        out[valid] = transform.pca.transform(x[valid])
    return out


def transform_hmm_a_raw(raw_frame: pd.DataFrame, transform: FoldTransform):
    scaled = transform_block_coordinates(raw_frame, transform.m0_scaler)
    return transform_hmm_a(scaled, transform)


def fit_hmm_b(train_raw: pd.DataFrame):
    x = train_raw[list(HMM_B_COLUMNS)].to_numpy(dtype=float)
    valid = np.isfinite(x).all(axis=1)
    if int(valid.sum()) < 2:
        raise ValueError("Insufficient complete descriptor rows for HMM-B scaling")
    medians, scales = _fit_robust_matrix(train_raw.loc[valid], list(HMM_B_COLUMNS))
    transform = FoldTransform(
        branch="HMM-B",
        columns=list(HMM_B_COLUMNS),
        medians=medians,
        scales=scales,
        pca=None,
        output_columns=list(HMM_B_COLUMNS),
    )
    return transform, transform_hmm_b(train_raw, transform)


def transform_hmm_b(frame: pd.DataFrame, transform: FoldTransform):
    x = frame[transform.columns].to_numpy(dtype=float)
    valid = np.isfinite(x).all(axis=1)
    out = np.full_like(x, np.nan, dtype=float)
    out[valid] = (x[valid] - transform.medians) / transform.scales
    return out
