from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.data import TARGET_IDS
from scripts.global_macro_research.h6.shared_state.m1_profiles import (
    _weighted_summary,
    build_oos_period_profiles,
    build_purged_train_profiles,
)


class M1ProfilesTests(unittest.TestCase):
    def test_weighted_summary_uses_posterior_weights(self):
        result = _weighted_summary(
            np.array([0.0, 10.0]),
            np.array([0.9, 0.1]),
        )
        self.assertAlmostEqual(result["weighted_mean"], 1.0)
        self.assertAlmostEqual(result["kish_ess"], 1.0 / (0.9**2 + 0.1**2))
        self.assertEqual(result["weighted_q25"], 0.0)
        self.assertEqual(result["weighted_q75"], 0.0)

    def test_purged_train_profiles_use_only_completed_targets_and_supported_states(self):
        rows = []
        for i, date in enumerate(["2019-12-01", "2019-12-02", "2019-12-03"]):
            row = {
                "fold_id": "2020-01",
                "first_oos_date": "2020-01-01",
                "decision_date": date,
                "branch": "M1-A",
                "k": 2,
                "posterior_state_0": 0.8,
                "posterior_state_1": 0.2,
            }
            for instrument in TARGET_IDS:
                row[f"{instrument}__source_anchor"] = f"{instrument}-{i}"
                for horizon in (5, 20):
                    key = f"{instrument}__H{horizon}"
                    row[key] = 0.01 * (i + 1)
                    row[f"{key}__end_date"] = (
                        "2019-12-20" if i < 2 else "2020-01-02"
                    )
            rows.append(row)
        train = pd.DataFrame(rows)
        support = pd.DataFrame([
            {"fold_id": "2020-01", "branch": "M1-A", "k": 2, "state_id": 0, "state_status": "SUPPORTED"},
            {"fold_id": "2020-01", "branch": "M1-A", "k": 2, "state_id": 1, "state_status": "UNSUPPORTED_STATE"},
        ])
        profiles, periods = build_purged_train_profiles(train, support)
        selected = profiles[
            (profiles.instrument_id == "IMOEX")
            & (profiles.horizon == 5)
            & (profiles.state_id == 0)
        ].iloc[0]
        self.assertEqual(selected["n_observations"], 2)
        self.assertAlmostEqual(selected["weighted_mean"], (0.01 * 0.8 + 0.02 * 0.8) / 1.6)
        self.assertEqual(selected["profile_status"], "PROFILE_COMPUTED")
        unsupported = profiles[
            (profiles.instrument_id == "IMOEX")
            & (profiles.horizon == 5)
            & (profiles.state_id == 1)
        ].iloc[0]
        self.assertEqual(unsupported["profile_status"], "UNSUPPORTED_STATE")
        self.assertGreater(len(periods), 0)

    def test_oos_period_ess_uses_oos_posterior_and_exact_60_passes(self):
        rows = []
        for i in range(60):
            row = {
                "fold_id": f"fold-{i}",
                "decision_date": f"2024-01-{(i % 28) + 1:02d}",
                "branch": "M1-B",
                "k": 2,
                "period": "2024_onward",
                "posterior_state_0": 0.5,
                "posterior_state_1": 0.5,
            }
            for instrument in TARGET_IDS:
                for horizon in (5, 20):
                    key = f"{instrument}__H{horizon}"
                    row[key] = 0.001
                    row[f"{key}__end_date"] = "2024-02-01"
            rows.append(row)
        result = build_oos_period_profiles(pd.DataFrame(rows))
        cell = result[
            (result.instrument_id == "IMOEX")
            & (result.horizon == 5)
            & (result.state_id == 0)
        ].iloc[0]
        self.assertEqual(cell["kish_ess"], 60.0)
        self.assertTrue(cell["period_support_pass"])
        self.assertEqual(cell["support_basis"], "OOS_POSTERIOR_WEIGHTS")


if __name__ == "__main__":
    unittest.main()
