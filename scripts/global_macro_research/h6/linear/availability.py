from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

FEATURE_MIN_COVERAGE = 0.80
COMPLETE_ROW_MIN_COVERAGE = 0.80


@dataclass(frozen=True)
class AvailabilityResult:
    retained_features: tuple[str, ...]
    train_mask: np.ndarray
    feature_coverage: dict[str, float]
    complete_row_coverage: float
    available: bool
    reason: str


def select_fold_features(
    train: pd.DataFrame,
    candidate_features: list[str],
    feature_min_coverage: float = FEATURE_MIN_COVERAGE,
    complete_row_min_coverage: float = COMPLETE_ROW_MIN_COVERAGE,
) -> AvailabilityResult:
    """Apply the two frozen 80% gates using outer/inner training data only."""
    if train.empty:
        return AvailabilityResult((), np.zeros(0, dtype=bool), {}, 0.0, False, "EMPTY_TRAIN")
    coverage = {
        name: float(np.isfinite(train[name].to_numpy(dtype=float)).mean())
        for name in candidate_features
    }
    retained = tuple(
        name for name in candidate_features
        if coverage[name] >= feature_min_coverage
    )
    if not retained:
        return AvailabilityResult(
            (), np.zeros(len(train), dtype=bool), coverage, 0.0, False,
            "NO_FEATURE_PASSES_80_PERCENT",
        )
    matrix = train.loc[:, retained].to_numpy(dtype=float)
    complete = np.isfinite(matrix).all(axis=1)
    row_coverage = float(complete.mean())
    if row_coverage < complete_row_min_coverage:
        return AvailabilityResult(
            retained, complete, coverage, row_coverage, False,
            "COMPLETE_CASE_COVERAGE_BELOW_80_PERCENT",
        )
    return AvailabilityResult(
        retained, complete, coverage, row_coverage, True, "OK"
    )
