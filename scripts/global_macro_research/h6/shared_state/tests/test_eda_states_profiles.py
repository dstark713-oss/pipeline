from __future__ import annotations

import unittest
import numpy as np

from scripts.global_macro_research.h6.shared_state.eda_states_profiles import kish_ess


class EDAStatesProfileTests(unittest.TestCase):
    def test_exact_ess_60_passes_threshold(self):
        weights = np.ones(60)
        self.assertEqual(kish_ess(weights), 60.0)
        self.assertGreaterEqual(kish_ess(weights), 60.0)

    def test_kish_ess_uses_soft_weights_not_raw_count(self):
        weights = np.asarray([1.0, .5, .25, .125])
        expected = weights.sum() ** 2 / np.dot(weights, weights)
        self.assertAlmostEqual(kish_ess(weights), expected)
        self.assertLess(kish_ess(weights), len(weights))


if __name__ == "__main__":
    unittest.main()
