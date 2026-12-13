import sys
import unittest
from pathlib import Path

import numpy as np

P = Path(__file__).resolve().parents[2]
if str(P) not in sys.path:
    sys.path.insert(0, str(P))

from scripts.global_macro_research.h4_a2_sign_randomization import segmented_q_statistic, sign_randomization_test


class SignRandomizationTests(unittest.TestCase):
    def test_randomization_is_reproducible(self):
        rng = np.random.default_rng(11)
        x = rng.normal(size=500)
        seg = np.zeros(len(x), dtype=int)
        a = sign_randomization_test(x, seg, 10, repetitions=199, seed=31)
        b = sign_randomization_test(x, seg, 10, repetitions=199, seed=31)
        self.assertEqual(a, b)

    def test_ar_one_ordering_is_detected_against_random_signs(self):
        rng = np.random.default_rng(7)
        e = rng.normal(size=1200)
        x = np.zeros_like(e)
        for i in range(1, len(x)):
            x[i] = 0.55 * x[i - 1] + e[i]
        result = sign_randomization_test(
            x, np.zeros(len(x), dtype=int), 10, repetitions=499, seed=19
        )
        self.assertLess(result["p_value"], 0.01)

    def test_segment_boundary_does_not_create_cross_segment_pairs(self):
        x = np.array([0.1, 0.2, 0.3, -0.1, -0.2, -0.3])
        seg = np.array([0, 0, 0, 1, 1, 1])
        with self.assertRaises(ValueError):
            segmented_q_statistic(x, seg, 3)

    def test_higher_lag_statistic_contains_lower_lag_contribution(self):
        rng = np.random.default_rng(4)
        x = rng.normal(size=500)
        seg = np.zeros(len(x), dtype=int)
        q5 = segmented_q_statistic(x, seg, 5)
        q10 = segmented_q_statistic(x, seg, 10)
        self.assertGreaterEqual(q10, q5)


if __name__ == "__main__":
    unittest.main()
