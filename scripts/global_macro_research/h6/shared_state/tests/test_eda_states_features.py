from __future__ import annotations

import unittest
import numpy as np

from scripts.global_macro_research.h6.shared_state.eda_states_features import (
    biased_abs_return_acf_mean, linear_q90_abs, _trailing_returns,
)


class EDAStatesFeatureTests(unittest.TestCase):
    def test_linear_q90_matches_numpy_linear_quantile(self):
        values = np.linspace(-0.2, 0.3, 63)
        self.assertAlmostEqual(linear_q90_abs(values), float(np.quantile(np.abs(values), .9, method="linear")))

    def test_biased_acf_matches_hand_calculation(self):
        values = np.asarray([0.1, 0.4, 0.2, 0.8, 0.3, 0.5] * 21, dtype=float)
        x = np.abs(values)
        centered = x - x.mean()
        denominator = np.dot(centered, centered)
        expected = np.mean([
            np.dot(centered[lag:], centered[:-lag]) / denominator
            for lag in range(1, 6)
        ])
        self.assertAlmostEqual(biased_abs_return_acf_mean(values), expected)

    def test_acf_constant_series_is_unavailable(self):
        self.assertTrue(np.isnan(biased_abs_return_acf_mean(np.ones(126))))

    def test_segment_break_is_not_bridged(self):
        series = type("S", (), {})()
        series.changes = np.r_[np.nan, np.ones(130)]
        series.segments = np.r_[np.ones(65), np.full(66, 2)]
        values, status = _trailing_returns(series, 130, 126)
        self.assertIsNone(values)
        self.assertEqual(status, "CONTINUITY_BREAK")


if __name__ == "__main__":
    unittest.main()
