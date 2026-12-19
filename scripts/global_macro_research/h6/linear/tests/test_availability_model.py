from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.linear.availability import select_fold_features
from scripts.global_macro_research.h6.linear.metrics import _probability_metrics
from scripts.global_macro_research.h6.linear.model import (
    PARAMETER_GRID, _inner_splits, climatology_probabilities, fit_predict, make_labels,
)


class AvailabilityAndModelTests(unittest.TestCase):
    def test_feature_and_complete_case_gates(self):
        frame = pd.DataFrame({
            "a": [1., 2., 3., 4., 5., 6., 7., 8., 9., 10.],
            "b": [1., 2., 3., 4., 5., 6., 7., 8., np.nan, 10.],
            "c": [np.nan, np.nan, np.nan, 1., 1., 1., 1., 1., 1., 1.],
        })
        result = select_fold_features(frame, ["a", "b", "c"])
        self.assertTrue(result.available)
        self.assertEqual(result.retained_features, ("a", "b"))
        self.assertAlmostEqual(result.complete_row_coverage, .9)

    def test_complete_case_gate_fails_without_iterative_rescue(self):
        frame = pd.DataFrame({
            "a": [np.nan, np.nan, 1., 1., 1., 1., 1., 1., 1., 1.],
            "b": [1., 1., np.nan, np.nan, 1., 1., 1., 1., 1., 1.],
        })
        result = select_fold_features(frame, ["a", "b"])
        self.assertFalse(result.available)
        self.assertEqual(result.reason, "COMPLETE_CASE_COVERAGE_BELOW_80_PERCENT")
        self.assertAlmostEqual(result.complete_row_coverage, .6)

    def test_binary_and_quintile_labels(self):
        binary, _ = make_labels(np.asarray([-1., 0., 1.]), "binary")
        np.testing.assert_array_equal(binary, [0, 0, 1])
        quintile, cutoffs = make_labels(np.arange(100, dtype=float), "quintile")
        self.assertEqual(len(cutoffs), 4)
        self.assertEqual(set(np.unique(quintile)), {0, 1, 2, 3, 4})

    def test_elastic_net_probabilities_are_aligned_to_full_class_set(self):
        rng = np.random.default_rng(29)
        x = rng.normal(size=(120, 3))
        y = (x[:, 0] > 0).astype(int)
        probs, warnings_count = fit_predict(
            x[:100], y[:100], x[100:], PARAMETER_GRID[1], 2
        )
        self.assertEqual(probs.shape, (20, 2))
        np.testing.assert_allclose(probs.sum(axis=1), 1.0)
        self.assertGreaterEqual(warnings_count, 0)


    def test_inner_splits_are_chronological_and_horizon_purged(self):
        dates = pd.date_range("2000-01-01", periods=300, freq="MS")
        frame = pd.DataFrame({
            "decision_date": dates,
            "target_end_close_date_h5": dates + pd.Timedelta(days=5),
        })
        splits = _inner_splits(frame, 5)
        self.assertEqual(len(splits), 3)
        for train_mask, validation_mask in splits:
            train = frame.loc[train_mask]
            validation = frame.loc[validation_mask]
            self.assertLess(train.decision_date.max(), validation.decision_date.min())
            self.assertLess(train.target_end_close_date_h5.max(), validation.decision_date.min())
            self.assertGreaterEqual(len(train), 252)


    def test_binary_brier_uses_positive_class_probability_once(self):
        result = _probability_metrics(
            np.asarray([1, 0]),
            np.asarray([[0.2, 0.8], [0.7, 0.3]]),
        )
        self.assertAlmostEqual(result["brier"], (0.2**2 + 0.3**2) / 2)

    def test_climatology_probabilities(self):
        p = climatology_probabilities(np.asarray([0, 0, 1, 2]), 5)
        np.testing.assert_allclose(p, [0.5, 0.25, 0.25, 0., 0.])


if __name__ == "__main__":
    unittest.main()
