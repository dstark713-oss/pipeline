from __future__ import annotations

import numpy as np
from scipy.optimize import linear_sum_assignment


def reconstruct_hmm_a_centroids(model, transform, scaler, raw_coordinate_columns):
    """Map PCA emission means into common raw M0 coordinate space."""
    if transform.pca is None:
        raise ValueError("HMM-A requires PCA transform")
    scaled_centers = transform.pca.inverse_transform(model.means_)
    medians = np.array([scaler.medians[c] for c in raw_coordinate_columns], dtype=float)
    iqrs = np.array([scaler.iqrs[c] for c in raw_coordinate_columns], dtype=float)
    return scaled_centers * iqrs + medians


def reconstruct_hmm_b_centroids(model, transform):
    return model.means_ * transform.scales + transform.medians


def align_centroids(previous, current):
    """Return current->previous assignment and full normalized RMS cost matrix."""
    a, b = np.asarray(previous, dtype=float), np.asarray(current, dtype=float)
    if a.ndim != 2 or b.ndim != 2 or a.shape != b.shape or not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("Centroid arrays must be finite and have identical shapes")
    diff = a[:, None, :] - b[None, :, :]
    cost = np.sqrt(np.mean(diff * diff, axis=2))
    rows, cols = linear_sum_assignment(cost)
    mapping = np.empty(len(rows), dtype=int)
    mapping[cols] = rows
    return mapping, cost


def reorder_model_states(model, current_to_canonical):
    order = np.argsort(np.asarray(current_to_canonical, dtype=int))
    model.startprob_ = model.startprob_[order]
    model.transmat_ = model.transmat_[np.ix_(order, order)]
    model.means_ = model.means_[order]
    model.covars_ = model.covars_[order]
    return model
