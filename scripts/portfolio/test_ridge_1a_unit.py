from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.portfolio.test_ridge_1a import (
    FOLDS,
    GROUPS,
    _assign_groups,
    _build_contrasts,
    _circular_bootstrap_means,
    _holm_adjust,
    _nw_mean,
)


class Ridge1AStatisticsTests(unittest.TestCase):
    def test_holm_adjustment_for_two_primary_contrasts(self):
        adjusted = _holm_adjust({"first": 0.01, "second": 0.04})
        self.assertAlmostEqual(adjusted["first"], 0.02)
        self.assertAlmostEqual(adjusted["second"], 0.04)

    def test_newey_west_constant_series_has_zero_standard_error(self):
        result = _nw_mean(np.full(100, 0.0125))
        self.assertEqual(result["n"], 100)
        self.assertAlmostEqual(result["mean"], 0.0125)
        self.assertAlmostEqual(result["se"], 0.0)
        self.assertAlmostEqual(result["lower"], 0.0125)

    def test_circular_bootstrap_is_reproducible_and_preserves_constant_mean(self):
        values = np.full(120, -0.003)
        first = _circular_bootstrap_means(
            values, reps=200, block_length=20, rng=np.random.default_rng(42)
        )
        second = _circular_bootstrap_means(
            values, reps=200, block_length=20, rng=np.random.default_rng(42)
        )
        np.testing.assert_allclose(first, second)
        np.testing.assert_allclose(first, -0.003)

    def test_four_way_partition_has_expected_top10_overlap(self):
        names = [f"SEC{i:02d}" for i in range(20)]
        frame = pd.DataFrame({
            "formation_date": pd.Timestamp("2020-01-03"),
            "fold_id": "wf1",
            "secid": names,
            "reference_rs_240_60_rank": np.arange(20, 0, -1, dtype=float),
            "prediction": np.arange(20, dtype=float),
            "target_relative_return": np.linspace(-0.02, 0.02, 20),
            "target_future_percentile": np.linspace(0.025, 0.975, 20),
        })
        grouped, date_groups, overlap = _assign_groups(frame)
        self.assertEqual(int(overlap.iloc[0]["both_n"]), 0)
        self.assertEqual(int((grouped["group"] == "rs_only").sum()), 10)
        self.assertEqual(int((grouped["group"] == "ridge_only").sum()), 10)
        self.assertEqual(int((grouped["group"] == "neither").sum()), 0)
        self.assertEqual(set(grouped["group"].unique()), {"rs_only", "ridge_only"})

    def test_contrasts_are_paired_on_common_dates_and_reindexed_to_sessions(self):
        records = []
        session_dates = pd.bdate_range("2020-01-01", periods=4)
        for fold, date in zip(FOLDS, session_dates):
            means = {"both": 0.02, "rs_only": 0.005, "ridge_only": 0.01, "neither": -0.002}
            for group in GROUPS:
                records.append({
                    "formation_date": date,
                    "fold_id": fold,
                    "group": group,
                    "n": 1,
                    "mean_relative_return": means[group],
                    "mean_target_percentile": 0.5,
                })
        full, contrasts = _build_contrasts(pd.DataFrame(records), session_dates)
        self.assertEqual(int(full["matched_primary_date"].sum()), 4)
        for fold in FOLDS:
            self.assertEqual(len(contrasts["BOTH − RS-only"][fold]), 1)
            self.assertAlmostEqual(contrasts["BOTH − RS-only"][fold][0], 0.015)
            self.assertAlmostEqual(contrasts["BOTH − Ridge-only"][fold][0], 0.01)


if __name__ == "__main__":
    unittest.main()
