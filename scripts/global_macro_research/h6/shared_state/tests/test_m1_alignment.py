from __future__ import annotations

import unittest
from types import SimpleNamespace

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA

from scripts.global_macro_research.h6.shared_state.coordinates import (
    MACRO_FEATURES,
    WINDOWS,
    RobustScaler,
    transform_block_coordinates,
)
from scripts.global_macro_research.h6.shared_state.data import TARGET_IDS
from scripts.global_macro_research.h6.shared_state.m1_alignment import (
    align_m1a_fold_centroids,
    align_m1b_fold_centroids,
    posterior_agreement,
)
from scripts.global_macro_research.h6.shared_state.m1_features import (
    FEATURE_COLUMNS,
    M1BScaler,
    TARGET_ORDER,
)
from scripts.global_macro_research.h6.shared_state.m1_models import (
    GMMFit,
    PCARepresentation,
)


def _fit(model, k: int) -> GMMFit:
    return GMMFit(
        model=model,
        train_posterior=np.empty((0, k)),
        test_posterior=np.empty((0, k)),
        n_train=100,
        n_test=0,
        k=k,
    )


def _m1b_scaler() -> M1BScaler:
    return M1BScaler(
        log_rv63_medians={iid: 0.0 for iid in TARGET_ORDER},
        feature_medians={name: 0.0 for name in FEATURE_COLUMNS},
        feature_iqrs={name: 1.0 for name in FEATURE_COLUMNS},
        valid={name: True for name in FEATURE_COLUMNS},
    )


def _m1a_scaler_and_columns():
    raw_columns = [
        f"{iid}__h{window}"
        for iid in TARGET_IDS
        for window in WINDOWS
    ] + list(MACRO_FEATURES)
    scaler = RobustScaler(
        medians={name: 0.0 for name in raw_columns},
        iqrs={name: 1.0 for name in raw_columns},
        valid={name: True for name in raw_columns},
    )
    raw = pd.DataFrame([{name: 0.0 for name in raw_columns}])
    transformed = transform_block_coordinates(raw, scaler)
    columns = [name for name in transformed if name != "complete_model_input"]
    return scaler, len(columns)


class M1AAlignmentTests(unittest.TestCase):
    def test_pca_centroids_are_compared_after_inverse_mapping_to_common_space(self):
        rng = np.random.default_rng(42)
        scaler, n_coordinates = _m1a_scaler_and_columns()
        train = rng.normal(size=(80, n_coordinates))
        pca = PCA(n_components=8, svd_solver="full").fit(train)
        centers = rng.normal(size=(2, 4))
        previous_model = SimpleNamespace(means_=centers)
        current_model = SimpleNamespace(means_=centers[::-1].copy())
        previous_pca = PCARepresentation(
            pca=pca,
            n_components=4,
            explained_variance_ratio=float(np.sum(pca.explained_variance_ratio_[:4])),
            train_scores=pca.transform(train)[:, :4],
            test_scores=np.empty((0, 4)),
        )
        current_pca = previous_pca
        result = align_m1a_fold_centroids(
            _fit(previous_model, 2), previous_pca, scaler,
            _fit(current_model, 2), current_pca, scaler,
        )
        np.testing.assert_array_equal(result.previous_to_current, np.array([1, 0]))
        np.testing.assert_allclose(result.matched_distances, 0.0, atol=1e-12)
        self.assertEqual(result.coordinate_dimension, n_coordinates)


class M1BAlignmentTests(unittest.TestCase):
    def test_m1b_centroids_rebase_instrument_volatility_references(self):
        previous_scaler = _m1b_scaler()
        current_scaler = _m1b_scaler()
        current_scaler.log_rv63_medians["IMOEX"] = 1.0
        current_scaler.log_rv63_medians["SP500_INDEX"] = 1.0
        current_scaler.log_rv63_medians["NASDAQ100_INDEX"] = 3.0

        centers = np.zeros((2, len(FEATURE_COLUMNS)))
        centers[0, 0] = -2.0
        centers[1, 0] = 2.0
        previous_model = SimpleNamespace(means_=centers)
        current_centers = centers[::-1].copy()
        volatility_index = FEATURE_COLUMNS.index("IMOEX__volatility_level_63")
        current_centers[:, volatility_index] = -1.0
        pair_level = FEATURE_COLUMNS.index("US_EQUITIES__volatility_level_63")
        pair_spread = FEATURE_COLUMNS.index("US_EQUITIES__volatility_level_63_divergence")
        current_centers[:, pair_level] = -2.0
        current_centers[:, pair_spread] = 2.0
        current_model = SimpleNamespace(means_=current_centers)
        result = align_m1b_fold_centroids(
            _fit(previous_model, 2), previous_scaler,
            _fit(current_model, 2), current_scaler,
        )
        np.testing.assert_array_equal(result.previous_to_current, np.array([1, 0]))
        np.testing.assert_allclose(result.matched_distances, 0.0, atol=1e-12)
        self.assertEqual(result.coordinate_dimension, len(FEATURE_COLUMNS))


class PosteriorAgreementTests(unittest.TestCase):
    def test_current_posterior_columns_are_reordered_before_comparison(self):
        scaler = _m1b_scaler()
        centers = np.zeros((2, len(FEATURE_COLUMNS)))
        centers[0, 0] = -1.0
        centers[1, 0] = 1.0
        alignment = align_m1b_fold_centroids(
            _fit(SimpleNamespace(means_=centers), 2), scaler,
            _fit(SimpleNamespace(means_=centers[::-1].copy()), 2), scaler,
        )
        previous = np.array([[0.9, 0.1], [0.2, 0.8]])
        current = previous[:, ::-1]
        dates = np.array(["2024-01-01", "2024-01-02"])
        result = posterior_agreement(previous, current, dates, dates.copy(), alignment)
        self.assertAlmostEqual(result.mean_absolute_probability_difference, 0.0)
        self.assertAlmostEqual(result.hard_state_agreement, 1.0)
        self.assertEqual(result.n_observations, 2)
        with self.assertRaises(ValueError):
            posterior_agreement(previous, current, dates, dates[::-1], alignment)


if __name__ == "__main__":
    unittest.main()
