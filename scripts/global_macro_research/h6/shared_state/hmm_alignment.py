from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from .coordinates import transform_block_coordinates


def _hmm_a_reconstruct_raw_centroids(model, transform):
    scaled_centers=transform.pca.inverse_transform(model.means_)
    scaler=transform.m0_scaler
    raw={}
    for name in scaler.medians:
        z_name=f"z__{name}"
        if z_name not in transform.columns:
            raise ValueError(f"HMM-A PCA input is missing reconstructible coordinate {z_name}")
        index=transform.columns.index(z_name)
        raw[name]=scaled_centers[:,index]*scaler.iqrs[name]+scaler.medians[name]
    return pd.DataFrame(raw)


def project_prior_hmm_a_centroids(previous_model, previous_transform, current_transform):
    """Project prior centroids through raw M0 features into current fold PCA space."""
    raw=_hmm_a_reconstruct_raw_centroids(previous_model,previous_transform)
    current_scaled=transform_block_coordinates(raw,current_transform.m0_scaler)
    x=current_scaled[current_transform.columns].to_numpy(dtype=float)
    if not np.isfinite(x).all():
        raise ValueError("Prior HMM-A centroids cannot be represented in current M0 coordinates")
    return current_transform.pca.transform(x)


def project_prior_hmm_b_centroids(previous_model, previous_transform, current_transform):
    raw=previous_model.means_*previous_transform.scales+previous_transform.medians
    return (raw-current_transform.medians)/current_transform.scales


def align_centroids(previous_in_current_space, current):
    """Return current->previous assignment and full normalized RMS cost matrix."""
    a,b=np.asarray(previous_in_current_space,dtype=float),np.asarray(current,dtype=float)
    if a.ndim!=2 or b.ndim!=2 or a.shape!=b.shape or not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("Centroid arrays must be finite and have identical shapes")
    diff=a[:,None,:]-b[None,:,:]
    cost=np.sqrt(np.mean(diff*diff,axis=2))
    rows,cols=linear_sum_assignment(cost)
    mapping=np.empty(len(rows),dtype=int)
    mapping[cols]=rows
    return mapping,cost


def reorder_model_states(model,current_to_canonical):
    order=np.argsort(np.asarray(current_to_canonical,dtype=int))
    model.startprob_=model.startprob_[order]
    model.transmat_=model.transmat_[np.ix_(order,order)]
    model.means_=model.means_[order]
    model.covars_=model.covars_[order]
    return model
