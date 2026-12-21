from __future__ import annotations

import unittest
import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.eda_states_inference import (
    build_eda_hypothesis_grid, build_prospective_family,
    holm_adjust_complete_prospective_family, newey_west_joint_test,
)


class EDAStatesInferenceTests(unittest.TestCase):
    def test_joint_hac_uses_registered_dimension_and_lag(self):
        rng = np.random.default_rng(42)
        x = rng.normal(size=(180, 10))
        y = x @ np.linspace(-.2, .2, 10) + rng.normal(scale=.5, size=180)
        positions = np.arange(180)
        result = newey_west_joint_test(y, x, positions, lag=4)
        self.assertEqual(result["status"], "TESTED")
        self.assertEqual(result["degrees_of_freedom"], 10)
        self.assertEqual(result["hac_lag"], 4)

    def test_grid_is_exactly_40(self):
        grid = build_eda_hypothesis_grid()
        self.assertEqual(len(grid), 40)
        self.assertEqual(grid.test_id.nunique(), 40)

    def test_prospective_family_is_140_and_holm_is_blocked_when_incomplete(self):
        eda = build_eda_hypothesis_grid()
        eda["status"] = "TESTED"
        eda["p_value"] = .5
        family = build_prospective_family(eda)
        self.assertEqual(len(family), 140)
        with self.assertRaisesRegex(ValueError, "blocked"):
            holm_adjust_complete_prospective_family(family)

    def test_hac_preserves_grid_gaps(self):
        y = np.asarray([1., 2., 1., 3., 2., 4.])
        x = np.column_stack([np.linspace(0, 1, 6), np.linspace(1, 0, 6)])
        result = newey_west_joint_test(y, x, np.asarray([0, 1, 3, 4, 7, 8]), lag=2)
        self.assertIn(result["status"], {"TESTED", "SINGULAR_HAC_COVARIANCE", "RANK_DEFICIENT_DESIGN"})

    def test_h20_uses_lag_19(self):
        rng = np.random.default_rng(19)
        x = rng.normal(size=(240, 20))
        y = x @ rng.normal(size=20) + rng.normal(size=240)
        result = newey_west_joint_test(y, x, np.arange(240), lag=19)
        self.assertEqual(result["hac_lag"], 19)

    def test_complete_prospective_family_can_be_holm_adjusted(self):
        eda = build_eda_hypothesis_grid()
        eda["status"] = "TESTED"
        eda["p_value"] = np.linspace(.001, .9, 40)
        family = build_prospective_family(eda)
        family["status"] = "TESTED"
        family["p_value"] = pd.to_numeric(family["p_value"], errors="coerce").fillna(.99)
        adjusted = holm_adjust_complete_prospective_family(family)
        self.assertEqual(len(adjusted), 140)
        self.assertTrue((adjusted["holm_adjusted_p"] >= adjusted["p_value"]).all())


if __name__ == "__main__":
    unittest.main()
