from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from .coordinates import BLOCKS, MACRO_FEATURES, WINDOWS, transform_block_coordinates
from .data import TARGET_IDS


def _hmm_a_reconstruct_raw_centroids(model, transform):
    """Invert retained PCA coordinates into raw M0 features for re-projection."""
    scaled_centers = transform.pca.inverse_transform(model.means_)
    columns = transform.columns
    scaler = transform.m0_scaler
    raw = {}

    def coordinate(name):
        if name not in columns:
            raise ValueError(f"HMM-A PCA coordinates missing {name}")
        return scaled_centers[:, columns.index(name)]

    for window in WINDOWS:
        for block_name, members in BLOCKS.items():
            block = coordinate(f"block__{block_name}__h{window}")
            if len(members) == 1:
                standardized = {members[0]: block}
            else:
                spread = coordinate(f"pair__{block_name}__signed_spread__h{window}")
                standardized = {
                    members[0]: block + 0.5 * spread,
                    members[1]: block - 0.5 * spread,
                }
            for instrument_id, z_value in standardized.items():
                feature = f"{instrument_id}__h{window}"
                raw[feature] = z_value * scaler.iqrs[feature] + scaler.medians[feature]

    for feature in MACRO_FEATURES:
        z_value = coordinate(f"z__{feature}")
        raw[feature] = z_value * scaler.iqrs[feature] + scaler.medians[feature]

    return pd.DataFrame(raw)


def project_prior_hmm_a_centroids(previous_model, previous_transform, current_transform):
    """Project prior M0 centroids through current fold scaling and PCA."""
    raw = _hmm_a_reconstruct_raw_centroids(previous_model, previous_transform)
    current_scaled = transform_block_coordinates(raw, current_transform.m0_scaler)
    x = current_scaled[current_transform.columns].to_numpy(dtype=float)
    if not np.isfinite(x).all():
        raise ValueError("Prior HMM-A centroids cannot be represented in current M0 coordinates")
    return current_transform.pca.transform(x)


def project_prior_hmm_b_centroids(previous_model, previous_transform, current_transform):
    raw = previous_model.means_ * previous_transform.scales + previous_transform.medians
    return (raw - current_transform.medians) / current_transform.scales


def align_centroids(previous_in_current_space, current):
    """Return current->previous assignment and full normalized RMS cost matrix."""
    previous = np.asarray(previous_in_current_space, dtype=float)
    current = np.asarray(current, dtype=float)
    if (
        previous.ndim != 2
        or current.ndim != 2
        or previous.shape != current.shape
        or not np.isfinite(previous).all()
        or not np.isfinite(current).all()
    ):
        raise ValueError("Centroid arrays must be finite and have identical shapes")
    differences = previous[:, None, :] - current[None, :, :]
    costs = np.sqrt(np.mean(differences * differences, axis=2))
    rows, columns = linear_sum_assignment(costs)
    current_to_canonical = np.empty(len(rows), dtype=int)
    current_to_canonical[columns] = rows
    return current_to_canonical, costs


def reorder_model_states(model, current_to_canonical):
    order = np.argsort(np.asarray(current_to_canonical, dtype=int))
    model.startprob_ = model.startprob_[order]
    model.transmat_ = model.transmat_[np.ix_(order, order)]
    model.means_ = model.means_[order]
    model.covars_ = model.covars_[order]
    return model
