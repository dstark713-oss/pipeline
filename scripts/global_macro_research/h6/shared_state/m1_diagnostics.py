from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist


LOW_CONFIDENCE_THRESHOLDS = {2: 0.60, 3: 0.50}
POSTERIOR_SUM_ATOL = 1e-8
OOD_REFERENCE_QUANTILE = 0.95
DEFAULT_STATE_MASS_THRESHOLD = 0.05
DEFAULT_STATE_ESS_THRESHOLD = 60.0


@dataclass(frozen=True)
class PosteriorConfidenceDiagnostics:
    k: int
    threshold: float
    n_observations: int
    low_confidence_count: int
    low_confidence_share: float
    median_max_posterior: float
    q10_max_posterior: float
    low_confidence_flags: np.ndarray


@dataclass(frozen=True)
class DistributionShiftDiagnostics:
    n_train: int
    n_oos: int
    coordinate_dimension: int
    reference_quantile: float
    train_loo_distance_threshold: float
    oos_distance_median: float
    oos_distance_q75: float
    oos_distance_q90: float
    oos_distance_q95: float
    oos_distance_max: float
    out_of_domain_count: int
    out_of_domain_share: float
    oos_nearest_train_distances: np.ndarray
    oos_out_of_domain_flags: np.ndarray
    oos_status: np.ndarray


def _validate_posterior(posterior: np.ndarray, name: str) -> np.ndarray:
    values = np.asarray(posterior, dtype=float)
    if values.ndim != 2 or values.shape[1] not in (2, 3):
        raise ValueError(f"{name} must be a 2D posterior matrix with K=2 or K=3")
    if values.shape[0] == 0:
        raise ValueError(f"{name} must contain at least one observation")
    if not np.isfinite(values).all():
        raise ValueError(f"{name} contains non-finite probabilities")
    if np.any(values < 0.0) or np.any(values > 1.0):
        raise ValueError(f"{name} probabilities must lie in [0, 1]")
    if not np.allclose(values.sum(axis=1), 1.0, atol=POSTERIOR_SUM_ATOL, rtol=0.0):
        raise ValueError(f"{name} rows must sum to one; probabilities are not renormalized")
    return values


def kish_effective_sample_size(weights: np.ndarray) -> float:
    """Kish ESS for any non-negative weighted sample; returns zero for empty mass."""
    values = np.asarray(weights, dtype=float)
    if values.ndim != 1:
        raise ValueError("weights must be one-dimensional")
    if not np.isfinite(values).all() or np.any(values < 0.0):
        raise ValueError("weights must be finite and non-negative")
    total = float(np.sum(values))
    squared_total = float(np.dot(values, values))
    if squared_total <= 0.0:
        return 0.0
    return float(total * total / squared_total)


def state_support_diagnostics(
    train_posterior: np.ndarray,
) -> pd.DataFrame:
    """Summarize train-only occupancy and Kish effective support by state."""
    posterior = _validate_posterior(train_posterior, "train_posterior")
    mass_threshold = DEFAULT_STATE_MASS_THRESHOLD
    ess_threshold = DEFAULT_STATE_ESS_THRESHOLD

    n_observations, k = posterior.shape
    hard_labels = np.argmax(posterior, axis=1)
    rows: list[dict] = []
    for state_index in range(k):
        weights = posterior[:, state_index]
        weight_sum = float(np.sum(weights))
        ess = kish_effective_sample_size(weights)
        hard_count = int(np.sum(hard_labels == state_index))
        mass_share = weight_sum / n_observations
        rows.append({
            "state_id": state_index,
            "n_train_observations": int(n_observations),
            "posterior_mass": weight_sum,
            "posterior_mass_share": float(mass_share),
            "hard_occupancy_count": hard_count,
            "hard_occupancy_share": float(hard_count / n_observations),
            "kish_ess": ess,
            "mass_threshold": float(mass_threshold),
            "ess_threshold": float(ess_threshold),
            "unsupported_state": bool(
                mass_share < mass_threshold or ess < ess_threshold
            ),
            "state_status": (
                "UNSUPPORTED_STATE"
                if mass_share < mass_threshold or ess < ess_threshold
                else "SUPPORTED"
            ),
            "unsupported_reasons": ";".join(
                reason for reason, failed in (
                    ("POSTERIOR_MASS_BELOW_5_PERCENT", mass_share < mass_threshold),
                    ("KISH_ESS_BELOW_60", ess < ess_threshold),
                ) if failed
            ),
        })
    return pd.DataFrame(rows)


def posterior_confidence_diagnostics(
    oos_posterior: np.ndarray,
) -> PosteriorConfidenceDiagnostics:
    """Measure low-confidence OOS observations using max state posterior."""
    posterior = _validate_posterior(oos_posterior, "oos_posterior")
    k = int(posterior.shape[1])
    selected_threshold = LOW_CONFIDENCE_THRESHOLDS[k]

    confidence = np.max(posterior, axis=1)
    low_count = int(np.sum(confidence < selected_threshold))
    return PosteriorConfidenceDiagnostics(
        k=k,
        threshold=selected_threshold,
        n_observations=int(len(confidence)),
        low_confidence_count=low_count,
        low_confidence_share=float(low_count / len(confidence)),
        median_max_posterior=float(np.median(confidence)),
        q10_max_posterior=float(np.quantile(confidence, 0.10)),
        low_confidence_flags=(confidence < selected_threshold),
    )


def _validate_feature_matrix(
    values: np.ndarray,
    name: str,
    *,
    allow_empty: bool = False,
) -> np.ndarray:
    matrix = np.asarray(values, dtype=float)
    if matrix.ndim != 2 or matrix.shape[1] == 0:
        raise ValueError(f"{name} must be a 2D matrix with at least one coordinate")
    if not allow_empty and matrix.shape[0] == 0:
        raise ValueError(f"{name} must contain at least one observation")
    if not np.isfinite(matrix).all():
        raise ValueError(f"{name} must contain only finite coordinates")
    return matrix


def nearest_train_rms_distances(
    reference_values: np.ndarray,
    query_values: np.ndarray,
    *,
    chunk_size: int = 2048,
) -> np.ndarray:
    """Nearest-reference Euclidean distance divided by sqrt(coordinate dimension)."""
    reference = _validate_feature_matrix(reference_values, "reference_values")
    query = _validate_feature_matrix(query_values, "query_values", allow_empty=True)
    if reference.shape[1] != query.shape[1]:
        raise ValueError("Reference and query matrices must have matching dimensions")
    if chunk_size < 1:
        raise ValueError("chunk_size must be positive")
    if not len(query):
        return np.empty(0, dtype=float)

    scale = np.sqrt(reference.shape[1])
    nearest = np.empty(len(query), dtype=float)
    for start in range(0, len(query), chunk_size):
        stop = min(start + chunk_size, len(query))
        distances = cdist(query[start:stop], reference, metric="euclidean") / scale
        nearest[start:stop] = np.min(distances, axis=1)
    return nearest


def train_leave_one_out_rms_distances(
    train_values: np.ndarray,
    *,
    chunk_size: int = 2048,
) -> np.ndarray:
    """Each train row's nearest other train row, with no self-match."""
    train = _validate_feature_matrix(train_values, "train_values")
    if len(train) < 2:
        raise ValueError("At least two train observations are required for LOO distances")
    if chunk_size < 1:
        raise ValueError("chunk_size must be positive")

    scale = np.sqrt(train.shape[1])
    nearest = np.empty(len(train), dtype=float)
    for start in range(0, len(train), chunk_size):
        stop = min(start + chunk_size, len(train))
        distances = cdist(train[start:stop], train, metric="euclidean")
        local_rows = np.arange(stop - start)
        global_rows = np.arange(start, stop)
        distances[local_rows, global_rows] = np.inf
        nearest[start:stop] = np.min(distances, axis=1) / scale
    return nearest


@dataclass(frozen=True)
class GMMFoldDiagnostics:
    train_state_support: pd.DataFrame
    oos_confidence: PosteriorConfidenceDiagnostics | None
    distribution_shift: DistributionShiftDiagnostics


def distribution_shift_diagnostics(
    train_values: np.ndarray,
    oos_values: np.ndarray,
    *,
    chunk_size: int = 2048,
) -> DistributionShiftDiagnostics:
    """Compare OOS nearest-train distances with a train-only LOO q95 reference."""
    train = _validate_feature_matrix(train_values, "train_values")
    oos = _validate_feature_matrix(oos_values, "oos_values", allow_empty=True)
    if train.shape[1] != oos.shape[1]:
        raise ValueError("Train and OOS matrices must have matching dimensions")
    train_loo = train_leave_one_out_rms_distances(train, chunk_size=chunk_size)
    threshold = float(np.quantile(train_loo, OOD_REFERENCE_QUANTILE))
    oos_distances = nearest_train_rms_distances(
        train, oos, chunk_size=chunk_size
    )
    ood_flags = oos_distances > threshold
    if len(oos_distances):
        out_count = int(np.sum(ood_flags))
        quantiles = np.quantile(oos_distances, [0.50, 0.75, 0.90, 0.95])
        maximum = float(np.max(oos_distances))
        median, q75, q90, q95 = (float(value) for value in quantiles)
        out_share = float(out_count / len(oos_distances))
    else:
        out_count = 0
        median = q75 = q90 = q95 = maximum = float("nan")
        out_share = float("nan")

    return DistributionShiftDiagnostics(
        n_train=int(len(train)),
        n_oos=int(len(oos)),
        coordinate_dimension=int(train.shape[1]),
        reference_quantile=float(OOD_REFERENCE_QUANTILE),
        train_loo_distance_threshold=threshold,
        oos_distance_median=median,
        oos_distance_q75=q75,
        oos_distance_q90=q90,
        oos_distance_q95=q95,
        oos_distance_max=maximum,
        out_of_domain_count=out_count,
        out_of_domain_share=out_share,
        oos_nearest_train_distances=oos_distances,
        oos_out_of_domain_flags=ood_flags,
        oos_status=np.where(ood_flags, "OUT_OF_DOMAIN", "IN_DOMAIN"),
    )



def diagnose_gmm_fold(
    train_posterior: np.ndarray,
    oos_posterior: np.ndarray,
    train_coordinates: np.ndarray,
    oos_coordinates: np.ndarray,
) -> GMMFoldDiagnostics:
    """Compute the registered train support, OOS confidence and domain diagnostics."""
    train_probabilities = _validate_posterior(train_posterior, "train_posterior")
    oos_probabilities = np.asarray(oos_posterior, dtype=float)
    if (
        oos_probabilities.ndim != 2
        or oos_probabilities.shape[1] != train_probabilities.shape[1]
    ):
        raise ValueError("Train and OOS posterior matrices must have matching K")
    if len(oos_probabilities) and (
        not np.isfinite(oos_probabilities).all()
        or np.any(oos_probabilities < 0.0)
        or np.any(oos_probabilities > 1.0)
        or not np.allclose(
            oos_probabilities.sum(axis=1), 1.0, atol=POSTERIOR_SUM_ATOL, rtol=0.0
        )
    ):
        raise ValueError("OOS posterior rows must be finite probabilities summing to one")
    train_matrix = _validate_feature_matrix(train_coordinates, "train_coordinates")
    oos_matrix = _validate_feature_matrix(
        oos_coordinates, "oos_coordinates", allow_empty=True
    )
    if len(train_matrix) != len(train_probabilities):
        raise ValueError("Train coordinate and posterior row counts must match")
    if len(oos_matrix) != len(oos_probabilities):
        raise ValueError("OOS coordinate and posterior row counts must match")
    confidence = (
        posterior_confidence_diagnostics(oos_probabilities)
        if len(oos_probabilities) else None
    )
    return GMMFoldDiagnostics(
        train_state_support=state_support_diagnostics(train_probabilities),
        oos_confidence=confidence,
        distribution_shift=distribution_shift_diagnostics(
            train_matrix, oos_matrix
        ),
    )
