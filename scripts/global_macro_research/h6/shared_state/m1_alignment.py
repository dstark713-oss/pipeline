from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from .coordinates import (
    BLOCKS,
    MACRO_FEATURES,
    WINDOWS,
    transform_block_coordinates,
)
from .data import TARGET_IDS
from .m1_features import FEATURE_COLUMNS, PAIR_BLOCKS, TARGET_ORDER
from .m1_models import GMMFit, PCARepresentation
from .m1_features import M1BScaler


@dataclass(frozen=True)
class StateAlignment:
    """One-to-one previous-to-current state mapping and its centroid costs."""

    previous_to_current: np.ndarray
    cost_matrix: np.ndarray
    matched_distances: np.ndarray
    total_cost: float
    mean_cost: float
    normalized_mean_cost: float
    coordinate_dimension: int


@dataclass(frozen=True)
class PosteriorAgreement:
    """Agreement of two posterior matrices evaluated on the same ordered dates."""

    mean_absolute_probability_difference: float
    hard_state_agreement: float
    n_observations: int


def _m1a_coordinate_columns() -> list[str]:
    columns = [
        f"z__{iid}__h{window}"
        for iid in TARGET_IDS
        for window in WINDOWS
    ]
    columns.extend(f"z__{name}" for name in MACRO_FEATURES)
    for window in WINDOWS:
        for block in BLOCKS:
            if len(BLOCKS[block]) == 2:
                columns.extend([
                    f"pair__{block}__signed_spread__h{window}",
                    f"pair__{block}__absolute_spread__h{window}",
                ])
            columns.append(f"block__{block}__h{window}")
        columns.extend([
            f"cross_block_median__h{window}",
            f"cross_block_positive_share__h{window}",
            f"cross_block_iqr__h{window}",
        ])
    return columns


def _m1a_base_z_columns() -> list[str]:
    return [
        f"z__{iid}__h{window}"
        for iid in TARGET_IDS
        for window in WINDOWS
    ] + [f"z__{name}" for name in MACRO_FEATURES]


def _m1a_centroids_in_current_space(
    previous_centroids: np.ndarray,
    previous_scaler: Any,
    current_scaler: Any,
) -> np.ndarray:
    """Map old-fold M0 centroids into the newer fold's train-scaled M0 space."""
    centroids = np.asarray(previous_centroids, dtype=float)
    coordinate_columns = _m1a_coordinate_columns()
    base_columns = _m1a_base_z_columns()
    if centroids.ndim != 2 or centroids.shape[1] != len(coordinate_columns):
        raise ValueError("M1-A centroid dimension does not match the registered M0 coordinates")
    if not np.isfinite(centroids).all():
        raise ValueError("M1-A centroids must be finite")

    raw = pd.DataFrame(index=np.arange(len(centroids)))
    base_positions = {name: coordinate_columns.index(name) for name in base_columns}
    raw_names = [
        f"{iid}__h{window}"
        for iid in TARGET_IDS
        for window in WINDOWS
    ] + list(MACRO_FEATURES)
    for raw_name, z_name in zip(raw_names, base_columns):
        if not previous_scaler.valid.get(raw_name, False):
            raise ValueError(f"Previous M1-A scaler marks {raw_name} invalid")
        z_values = centroids[:, base_positions[z_name]]
        raw[raw_name] = (
            z_values * previous_scaler.iqrs[raw_name]
            + previous_scaler.medians[raw_name]
        )

    transformed = transform_block_coordinates(raw, current_scaler)
    current_columns = [
        name for name in transformed.columns if name != "complete_model_input"
    ]
    if current_columns != coordinate_columns:
        raise RuntimeError("M1-A coordinate ordering changed; alignment contract is invalid")
    values = transformed[current_columns].to_numpy(dtype=float)
    if values.shape[1] != len(coordinate_columns) or not np.isfinite(values).all():
        raise ValueError("M1-A centroids cannot be represented in the current fold coordinate space")
    return values


def _m1b_centroids_in_current_space(
    previous_centroids: np.ndarray,
    previous_scaler: M1BScaler,
    current_scaler: M1BScaler,
) -> np.ndarray:
    """Undo old M1-B scaling/references and apply the newer fold's references."""
    centroids = np.asarray(previous_centroids, dtype=float)
    if centroids.ndim != 2 or centroids.shape[1] != len(FEATURE_COLUMNS):
        raise ValueError("M1-B centroid dimension does not match the fixed 22-feature pack")
    if not np.isfinite(centroids).all():
        raise ValueError("M1-B centroids must be finite")

    unscaled = np.empty_like(centroids)
    for index, name in enumerate(FEATURE_COLUMNS):
        if not previous_scaler.valid.get(name, False):
            raise ValueError(f"Previous M1-B scaler marks {name} invalid")
        unscaled[:, index] = (
            centroids[:, index] * previous_scaler.feature_iqrs[name]
            + previous_scaler.feature_medians[name]
        )

    # Re-center volatility levels using the newer fold's instrument-level RV63 references.
    feature_index = {name: index for index, name in enumerate(FEATURE_COLUMNS)}
    for block, members in BLOCKS.items():
        level_name = f"{block}__volatility_level_63"
        level_idx = feature_index[level_name]
        if len(members) == 1:
            iid = members[0]
            if not np.isfinite(previous_scaler.log_rv63_medians[iid]) or not np.isfinite(
                current_scaler.log_rv63_medians[iid]
            ):
                raise ValueError(f"Missing fold-local log-RV reference for {iid}")
            unscaled[:, level_idx] += (
                previous_scaler.log_rv63_medians[iid]
                - current_scaler.log_rv63_medians[iid]
            )
            continue

        pair = next((name for name, pair_members in PAIR_BLOCKS.items() if pair_members == members), None)
        if pair is None:
            raise ValueError(f"Unregistered paired block: {block}")
        divergence_name = f"{pair}__volatility_level_63_divergence"
        divergence_idx = feature_index[divergence_name]
        first, second = members
        # level is the pair mean and divergence is first - second:
        # first = mean + divergence / 2; second = mean - divergence / 2.
        old_first = unscaled[:, level_idx] + unscaled[:, divergence_idx] / 2.0
        old_second = unscaled[:, level_idx] - unscaled[:, divergence_idx] / 2.0
        for iid in members:
            if not np.isfinite(previous_scaler.log_rv63_medians[iid]) or not np.isfinite(
                current_scaler.log_rv63_medians[iid]
            ):
                raise ValueError(f"Missing fold-local log-RV reference for {iid}")
        new_first = old_first + (
            previous_scaler.log_rv63_medians[first]
            - current_scaler.log_rv63_medians[first]
        )
        new_second = old_second + (
            previous_scaler.log_rv63_medians[second]
            - current_scaler.log_rv63_medians[second]
        )
        unscaled[:, level_idx] = (new_first + new_second) / 2.0
        unscaled[:, divergence_idx] = new_first - new_second

    scaled = np.empty_like(unscaled)
    for index, name in enumerate(FEATURE_COLUMNS):
        if not current_scaler.valid.get(name, False):
            raise ValueError(f"Current M1-B scaler marks {name} invalid")
        scaled[:, index] = (
            unscaled[:, index] - current_scaler.feature_medians[name]
        ) / current_scaler.feature_iqrs[name]
    if not np.isfinite(scaled).all():
        raise ValueError("M1-B aligned centroids are not finite")
    return scaled


def _minimum_cost_alignment(
    previous_centroids: np.ndarray,
    current_centroids: np.ndarray,
) -> StateAlignment:
    previous = np.asarray(previous_centroids, dtype=float)
    current = np.asarray(current_centroids, dtype=float)
    if previous.ndim != 2 or current.ndim != 2:
        raise ValueError("Centroid matrices must be two-dimensional")
    if previous.shape != current.shape or previous.shape[0] not in (2, 3):
        raise ValueError("Adjacent folds must have matching registered K=2 or K=3 centroid shapes")
    if not np.isfinite(previous).all() or not np.isfinite(current).all():
        raise ValueError("Centroid matrices must be finite")

    # RMS coordinate distance makes the magnitude interpretable across dimensions.
    delta = previous[:, None, :] - current[None, :, :]
    costs = np.sqrt(np.mean(np.square(delta), axis=2))
    row_indices, column_indices = linear_sum_assignment(costs)
    mapping = np.empty(previous.shape[0], dtype=int)
    mapping[row_indices] = column_indices
    matched = costs[row_indices, column_indices]
    mean_cost = float(np.mean(matched))
    return StateAlignment(
        previous_to_current=mapping,
        cost_matrix=costs,
        matched_distances=matched,
        total_cost=float(np.sum(matched)),
        mean_cost=mean_cost,
        normalized_mean_cost=mean_cost,
        coordinate_dimension=int(previous.shape[1]),
    )


def _inverse_pca_centroids(fit: GMMFit, representation: PCARepresentation) -> np.ndarray:
    """Invert only retained PCA axes; omitted axes contribute their fitted mean."""
    means = np.asarray(fit.model.means_, dtype=float)
    if means.ndim != 2 or means.shape[1] != representation.n_components:
        raise ValueError("GMM means do not match the retained PCA component count")
    full_scores = np.zeros((means.shape[0], representation.pca.components_.shape[0]))
    full_scores[:, :representation.n_components] = means
    return representation.pca.inverse_transform(full_scores)


def align_m1a_fold_centroids(
    previous_fit: GMMFit,
    previous_pca: PCARepresentation,
    previous_scaler: Any,
    current_fit: GMMFit,
    current_pca: PCARepresentation,
    current_scaler: Any,
) -> StateAlignment:
    """Compare adjacent M1-A GMM centroids in the newer fold's scaled M0 space."""
    if previous_fit.k != current_fit.k or previous_fit.k not in (2, 3):
        raise ValueError("Adjacent M1-A fits must use the same registered K")
    previous_m0 = _inverse_pca_centroids(previous_fit, previous_pca)
    current_m0 = _inverse_pca_centroids(current_fit, current_pca)
    previous_common = _m1a_centroids_in_current_space(
        previous_m0, previous_scaler, current_scaler
    )
    current_common = _m1a_centroids_in_current_space(
        current_m0, current_scaler, current_scaler
    )
    return _minimum_cost_alignment(previous_common, current_common)


def align_m1b_fold_centroids(
    previous_fit: GMMFit,
    previous_scaler: M1BScaler,
    current_fit: GMMFit,
    current_scaler: M1BScaler,
) -> StateAlignment:
    """Compare adjacent M1-B centroids in the newer fold's scaled 22-feature space."""
    if previous_fit.k != current_fit.k or previous_fit.k not in (2, 3):
        raise ValueError("Adjacent M1-B fits must use the same registered K")
    previous_common = _m1b_centroids_in_current_space(
        previous_fit.model.means_, previous_scaler, current_scaler
    )
    current_common = _m1b_centroids_in_current_space(
        current_fit.model.means_, current_scaler, current_scaler
    )
    return _minimum_cost_alignment(previous_common, current_common)


def posterior_agreement(
    previous_posterior: np.ndarray,
    current_posterior: np.ndarray,
    previous_dates: np.ndarray,
    current_dates: np.ndarray,
    alignment: StateAlignment,
) -> PosteriorAgreement:
    """Compare posteriors on explicitly identical dates after state-column matching."""
    previous = np.asarray(previous_posterior, dtype=float)
    current = np.asarray(current_posterior, dtype=float)
    old_dates = np.asarray(previous_dates).astype(str)
    new_dates = np.asarray(current_dates).astype(str)
    if old_dates.ndim != 1 or new_dates.ndim != 1 or not np.array_equal(old_dates, new_dates):
        raise ValueError("Posterior agreement requires the same ordered decision dates")
    if len(old_dates) != len(previous):
        raise ValueError("Posterior date count does not match posterior rows")
    if len(old_dates) == 0:
        raise ValueError("Posterior agreement requires at least one common decision date")
    if previous.ndim != 2 or current.ndim != 2 or previous.shape != current.shape:
        raise ValueError("Posterior matrices must have matching two-dimensional shapes")
    if previous.shape[1] != len(alignment.previous_to_current):
        raise ValueError("Posterior state dimension does not match alignment")
    if not np.isfinite(previous).all() or not np.isfinite(current).all():
        raise ValueError("Posterior matrices must be finite")
    reordered_current = current[:, alignment.previous_to_current]
    return PosteriorAgreement(
        mean_absolute_probability_difference=float(
            np.mean(np.abs(previous - reordered_current))
        ),
        hard_state_agreement=float(
            np.mean(np.argmax(previous, axis=1) == np.argmax(reordered_current, axis=1))
        ),
        n_observations=int(previous.shape[0]),
    )
