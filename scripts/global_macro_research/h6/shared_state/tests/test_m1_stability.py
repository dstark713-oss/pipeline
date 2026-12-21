from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.m1_stability import (
    positive_contribution,
    relative_mse_degradation,
    summarize_period_stability,
)


class M1StabilityTests(unittest.TestCase):
    def test_positive_contribution_uses_ess_times_positive_excess(self):
        self.assertAlmostEqual(positive_contribution(80.0, 0.02), 1.6)
        self.assertEqual(positive_contribution(80.0, -0.02), 0.0)

    def test_relative_mse_degradation_is_relative_not_percentage_points(self):
        self.assertAlmostEqual(relative_mse_degradation(1.05, 1.0), 0.05)
        self.assertAlmostEqual(relative_mse_degradation(0.90, 1.0), -0.10)
        self.assertTrue(np.isnan(relative_mse_degradation(1.0, 0.0)))

    def test_period_gates_use_ess_direction_and_positive_contribution_concentration(self):
        frame = pd.DataFrame([
            {"period": "pre_2020", "kish_ess": 60.0, "conditional_excess_mean": 0.01},
            {"period": "2020_2021", "kish_ess": 70.0, "conditional_excess_mean": 0.02},
            {"period": "2022_2023", "kish_ess": 80.0, "conditional_excess_mean": -0.01},
            {"period": "2024_onward", "kish_ess": 90.0, "conditional_excess_mean": 0.01},
        ])
        result = summarize_period_stability(frame)
        self.assertTrue(result["period_support_pass"])
        self.assertTrue(result["direction_consistency_pass"])
        self.assertAlmostEqual(
            result["max_positive_contribution_share"],
            (90.0 * 0.01) / (60.0 * 0.01 + 70.0 * 0.02 + 90.0 * 0.01),
        )
        self.assertTrue(result["positive_contribution_concentration_pass"])

    def test_period_concentration_fails_when_one_period_exceeds_sixty_percent(self):
        frame = pd.DataFrame([
            {"period": "pre_2020", "kish_ess": 60.0, "conditional_excess_mean": 0.10},
            {"period": "2020_2021", "kish_ess": 60.0, "conditional_excess_mean": 0.01},
            {"period": "2022_2023", "kish_ess": 60.0, "conditional_excess_mean": -0.01},
            {"period": "2024_onward", "kish_ess": 60.0, "conditional_excess_mean": 0.01},
        ])
        result = summarize_period_stability(frame)
        self.assertFalse(result["positive_contribution_concentration_pass"])

    def test_direction_requires_two_supported_periods_with_nonzero_same_sign(self):
        frame = pd.DataFrame([
            {"period": "pre_2020", "kish_ess": 60.0, "conditional_excess_mean": 0.01},
            {"period": "2020_2021", "kish_ess": 59.0, "conditional_excess_mean": 0.01},
            {"period": "2022_2023", "kish_ess": 70.0, "conditional_excess_mean": -0.01},
            {"period": "2024_onward", "kish_ess": 60.0, "conditional_excess_mean": 0.0},
        ])
        result = summarize_period_stability(frame)
        self.assertTrue(result["period_support_pass"])
        self.assertFalse(result["direction_consistency_pass"])


if __name__ == "__main__":
    unittest.main()
