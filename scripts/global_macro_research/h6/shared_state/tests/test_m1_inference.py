from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.data import TARGET_IDS
from scripts.global_macro_research.h6.shared_state.m1_inference import (
    FAMILY_SIZE,
    build_m1_confirmatory_tests,
    holm_adjust_fixed_family,
    newey_west_joint_test,
)


class M1InferenceTests(unittest.TestCase):
    def test_newey_west_joint_test_detects_registered_posterior_coordinates(self):
        rng = np.random.default_rng(29)
        n = 500
        p0 = rng.uniform(0.1, 0.9, n)
        posterior = np.column_stack([p0, 1.0 - p0])
        outcome = 0.4 * p0 + rng.normal(0.0, 0.05, n)
        result = newey_west_joint_test(
            outcome, posterior, np.arange(n), lag=4
        )
        self.assertEqual(result["status"], "TESTED")
        self.assertEqual(result["degrees_of_freedom"], 1)
        self.assertLess(result["p_value"], 0.01)

    def test_newey_west_preserves_gaps_in_original_time_grid(self):
        posterior = np.array([
            [0.2, 0.8], [0.4, 0.6], [0.6, 0.4], [0.8, 0.2],
            [0.3, 0.7], [0.7, 0.3],
        ])
        outcome = np.array([0.1, -0.1, 0.2, -0.2, 0.05, -0.05])
        positions = np.array([0, 1, 2, 7, 8, 9])
        result = newey_west_joint_test(outcome, posterior, positions, lag=2)
        self.assertEqual(result["status"], "TESTED")
        self.assertEqual(result["hac_lag"], 2)

    def test_holm_uses_complete_fixed_family_and_monotone_adjustment(self):
        p = np.ones(FAMILY_SIZE)
        p[:3] = [0.00001, 0.01, 0.04]
        frame = pd.DataFrame({"p_value": p})
        adjusted = holm_adjust_fixed_family(frame)
        values = adjusted.loc[:2, "holm_adjusted_p"].to_numpy()
        self.assertTrue(np.all(values <= 1.0))
        sorted_values = np.sort(adjusted["holm_adjusted_p"].to_numpy())
        self.assertTrue(np.all(np.diff(sorted_values) >= -1e-12))
        self.assertEqual(int(adjusted["holm_reject_0_05"].sum()), 1)
        with self.assertRaisesRegex(ValueError, "exactly 140"):
            holm_adjust_fixed_family(frame.iloc[:-1])

    def test_fixed_family_contains_80_m1_and_60_unavailable_placeholders(self):
        dates = pd.date_range("2020-01-01", periods=30, freq="D").strftime("%Y-%m-%d")
        train_rows = []
        oos_rows = []
        for branch in ("M1-A", "M1-B"):
            for k in (2, 3):
                for fold in ("fold-1",):
                    for i, date in enumerate(dates[:10]):
                        train = {
                            "fold_id": fold,
                            "first_oos_date": dates[10],
                            "decision_date": date,
                            "branch": branch,
                            "k": k,
                            "posterior_state_0": 0.7 if i % 2 else 0.3,
                            "posterior_state_1": 0.3 if i % 2 else 0.7,
                        }
                        if k == 3:
                            train["posterior_state_2"] = 0.0
                        for instrument in TARGET_IDS:
                            train[f"{instrument}__source_anchor"] = f"{instrument}-{i}"
                            for horizon in (5, 20):
                                key = f"{instrument}__H{horizon}"
                                train[key] = 0.001 * (i + 1)
                                train[f"{key}__end_date"] = dates[5 + i]
                        train_rows.append(train)
                    for i, date in enumerate(dates[10:]):
                        oos = {
                            "fold_id": fold,
                            "decision_date": date,
                            "branch": branch,
                            "k": k,
                            "period": "2020_2021",
                            "posterior_state_0": 0.7 if i % 2 else 0.3,
                            "posterior_state_1": 0.3 if i % 2 else 0.7,
                        }
                        if k == 3:
                            oos["posterior_state_2"] = 0.4
                            oos["posterior_state_0"] = 0.3
                            oos["posterior_state_1"] = 0.3
                        for instrument in TARGET_IDS:
                            for horizon in (5, 20):
                                key = f"{instrument}__H{horizon}"
                                oos[key] = 0.001 * (i + 1)
                                oos[f"{key}__end_date"] = dates[min(29, 11 + i)]
                        oos_rows.append(oos)
        result = build_m1_confirmatory_tests(
            pd.DataFrame(oos_rows), pd.DataFrame(train_rows)
        )
        self.assertEqual(len(result), 140)
        self.assertEqual(int(result.model.isin(["M1-A", "M1-B"]).sum()), 80)
        self.assertEqual(int((result.model == "M2").sum()), 40)
        self.assertEqual(int((result.model == "M3").sum()), 20)
        placeholders = result[result.model.isin(["M2", "M3"])]
        self.assertTrue((placeholders.p_value == 1.0).all())
        self.assertTrue((placeholders.holm_adjusted_p == 1.0).all())


if __name__ == "__main__":
    unittest.main()
