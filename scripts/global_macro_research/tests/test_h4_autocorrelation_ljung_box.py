import sys
import unittest
from pathlib import Path

import numpy as np

P = Path(__file__).resolve().parents[2]
if str(P) not in sys.path:
    sys.path.insert(0, str(P))

from h4_autocorrelation_ljung_box import holm_adjust, segmented_ljung_box


class LjungBoxTests(unittest.TestCase):
    def test_white_noise_not_strongly_rejected(self):
        rng = np.random.default_rng(42)
        x = rng.normal(size=3000)
        result = segmented_ljung_box(x, np.zeros(len(x), dtype=int), 20)
        self.assertGreater(result["p_value"], 0.001)
        self.assertEqual(result["n_segments"], 1)

    def test_ar_one_is_detected(self):
        rng = np.random.default_rng(7)
        e = rng.normal(size=3000)
        x = np.zeros_like(e)
        for i in range(1, len(x)):
            x[i] = 0.45 * x[i - 1] + e[i]
        result = segmented_ljung_box(x, np.zeros(len(x), dtype=int), 10)
        self.assertLess(result["p_value"], 1e-8)

    def test_segment_boundary_is_not_used(self):
        x = np.array([0.1, 0.2, 0.3, -0.1, -0.2, -0.3])
        segments = np.array([0, 0, 0, 1, 1, 1])
        with self.assertRaises(ValueError):
            segmented_ljung_box(x, segments, 3)

    def test_segmented_statistic_uses_only_eligible_segments(self):
        rng = np.random.default_rng(9)
        x = np.concatenate([rng.normal(size=100), rng.normal(size=100)])
        seg = np.repeat([0, 1], 100)
        result = segmented_ljung_box(x, seg, 10)
        self.assertEqual(result["n_segments"], 2)
        self.assertEqual(result["n_returns"], 200)
        self.assertEqual(result["degrees_freedom"], 20)

    def test_holm_adjustment(self):
        adjusted = holm_adjust([0.01, 0.04, 0.03])
        np.testing.assert_allclose(adjusted, [0.03, 0.06, 0.06])


if __name__ == "__main__":
    unittest.main()
