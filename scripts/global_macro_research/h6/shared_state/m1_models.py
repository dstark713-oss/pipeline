from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.mixture import GaussianMixture

from .coordinates import fit_robust_scaler, transform_block_coordinates
from .m1_features import fit_m1b_scaler, transform_m1b_features


STATE_COUNTS = (2, 3)
MAX_PCA_COMPONENTS = 8
PCA_VARIANCE_TARGET = 0.90
GMM_REG_COVAR = 1e-5
GMM_RANDOM_STATE = 29
GMM_N_INIT = 5


@dataclass(frozen=True)
class ExpandingFold:
    fold_id: str
    train_indices: np.ndarray
    test_indices: np.ndarray
    train_cutoff: str
    test_start: str
    test_end: str


@dataclass(frozen=True)
class PCARepresentation:
    pca: PCA
    n_components: int
    explained_variance_ratio: float
    train_scores: np.ndarray
    test_scores: np.ndarray


@dataclass(frozen=True)
class GMMFit:
    model: GaussianMixture
    train_posterior: np.ndarray
    test_posterior: np.ndarray
    n_train: int
    n_test: int
    k: int


def monthly_expanding_folds(decision_dates: Iterable[str]) -> list[ExpandingFold]:
    """Create chronological calendar-month test folds with all prior dates as train."""
    dates = pd.to_datetime(pd.Series(list(decision_dates)), errors="raise")
    if dates.empty:
        return []
    if dates.isna().any():
        raise ValueError("Decision dates contain NaT")
    normalized = dates.dt.normalize()
    if normalized.duplicated().any() or not normalized.is_monotonic_increasing:
        raise ValueError("Decision dates must be unique and strictly increasing")

    month_keys = normalized.dt.to_period("M")
    folds: list[ExpandingFold] = []
    for period in month_keys.drop_duplicates():
        test_mask = month_keys == period
        test_indices = np.flatnonzero(test_mask.to_numpy())
        train_indices = np.flatnonzero((month_keys < period).to_numpy())
        if not len(train_indices) or not len(test_indices):
            continue
        train_dates = normalized.iloc[train_indices]
        test_dates = normalized.iloc[test_indices]
        folds.append(
            ExpandingFold(
                fold_id=str(period),
                train_indices=train_indices,
                test_indices=test_indices,
                train_cutoff=train_dates.max().date().isoformat(),
                test_start=test_dates.min().date().isoformat(),
                test_end=test_dates.max().date().isoformat(),
            )
        )
    return folds


def prepare_m1a_fold(
    train_raw: pd.DataFrame, test_raw: pd.DataFrame
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, object]:
    """Fold-local M0 scaling and train-only PCA representation for M1-A."""
    scaler = fit_robust_scaler(train_raw)
    train_coordinates = transform_block_coordinates(train_raw, scaler)
    test_coordinates = transform_block_coordinates(test_raw, scaler)
    feature_columns = [
        column for column in train_coordinates.columns
        if column != "complete_model_input"
    ]
    train_values = train_coordinates[feature_columns].to_numpy(dtype=float)
    test_values = test_coordinates[feature_columns].to_numpy(dtype=float)
    train_valid = np.isfinite(train_values).all(axis=1)
    test_valid = np.isfinite(test_values).all(axis=1)
    return (
        train_values[train_valid], test_values[test_valid],
        train_valid, test_valid, scaler,
    )


def fit_m1a_pca(
    train_values: np.ndarray, test_values: np.ndarray
) -> PCARepresentation:
    """Fit PCA on train only; retain the minimum components for 90%, capped at 8."""
    train = np.asarray(train_values, dtype=float)
    test = np.asarray(test_values, dtype=float)
    if train.ndim != 2 or test.ndim != 2 or train.shape[1] != test.shape[1]:
        raise ValueError("M1-A train/test matrices must be 2D with matching columns")
    if not np.isfinite(train).all() or not np.isfinite(test).all():
        raise ValueError("M1-A PCA input must be complete and finite")
    if train.shape[0] < MAX_PCA_COMPONENTS or train.shape[1] < MAX_PCA_COMPONENTS:
        raise ValueError("M1-A PCA requires at least 8 train rows and 8 input coordinates")
    max_components = MAX_PCA_COMPONENTS

    pca = PCA(n_components=max_components, svd_solver="full")
    train_all = pca.fit_transform(train)
    cumulative = np.cumsum(pca.explained_variance_ratio_)
    reached = np.flatnonzero(cumulative >= PCA_VARIANCE_TARGET)
    n_components = int(reached[0] + 1) if len(reached) else max_components
    test_all = pca.transform(test) if len(test) else np.empty((0, max_components))
    return PCARepresentation(
        pca=pca,
        n_components=n_components,
        explained_variance_ratio=float(cumulative[n_components - 1]),
        train_scores=train_all[:, :n_components],
        test_scores=test_all[:, :n_components],
    )


def prepare_m1b_fold(
    train_raw: pd.DataFrame, test_raw: pd.DataFrame
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, object]:
    """Fit M1-B references/scaling on train rows and transform both partitions."""
    scaler = fit_m1b_scaler(train_raw)
    train_features = transform_m1b_features(train_raw, scaler)
    test_features = transform_m1b_features(test_raw, scaler)
    columns = [column for column in train_features if column != "complete_model_input"]
    train_values = train_features[columns].to_numpy(dtype=float)
    test_values = test_features[columns].to_numpy(dtype=float)
    train_valid = np.isfinite(train_values).all(axis=1)
    test_valid = np.isfinite(test_values).all(axis=1)
    return (
        train_values[train_valid], test_values[test_valid],
        train_valid, test_valid, scaler,
    )


def fit_gmm(train_values: np.ndarray, test_values: np.ndarray, k: int) -> GMMFit:
    """Fit one registered diagonal GMM and return train/OOS posterior matrices."""
    if k not in STATE_COUNTS:
        raise ValueError(f"Only registered state counts are allowed: {STATE_COUNTS}")
    train = np.asarray(train_values, dtype=float)
    test = np.asarray(test_values, dtype=float)
    if train.ndim != 2 or test.ndim != 2 or train.shape[1] != test.shape[1]:
        raise ValueError("GMM train/test matrices must be 2D with matching columns")
    if not np.isfinite(train).all() or not np.isfinite(test).all():
        raise ValueError("GMM input must be complete and finite")
    if train.shape[0] <= k:
        raise ValueError(f"GMM K={k} requires more than {k} train observations")

    model = GaussianMixture(
        n_components=k,
        covariance_type="diag",
        reg_covar=GMM_REG_COVAR,
        random_state=GMM_RANDOM_STATE,
        n_init=GMM_N_INIT,
    )
    model.fit(train)
    if not model.converged_:
        raise RuntimeError(f"GMM K={k} did not converge")
    train_posterior = model.predict_proba(train)
    test_posterior = model.predict_proba(test) if len(test) else np.empty((0, k))
    if not np.isfinite(train_posterior).all() or not np.isfinite(test_posterior).all():
        raise RuntimeError("GMM produced non-finite posterior probabilities")
    if len(test_posterior) and not np.allclose(test_posterior.sum(axis=1), 1.0, atol=1e-8):
        raise RuntimeError("GMM OOS posterior rows do not sum to one")
    return GMMFit(
        model=model,
        train_posterior=train_posterior,
        test_posterior=test_posterior,
        n_train=int(train.shape[0]),
        n_test=int(test.shape[0]),
        k=k,
    )
