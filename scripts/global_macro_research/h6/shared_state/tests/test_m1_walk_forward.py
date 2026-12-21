from __future__ import annotations

import unittest

import numpy as np
from types import SimpleNamespace

from scripts.global_macro_research.h6.shared_state.m1_walk_forward import (
    _compose_state_mapping,
    _period_label,
    _target_return,
    select_profile_training_observations,
)


class M1WalkForwardTests(unittest.TestCase):
    def test_composes_state_identity_across_adjacent_fold_mappings(self):
        canonical_to_previous = np.array([1, 0, 2])
        previous_to_current = np.array([2, 0, 1])
        np.testing.assert_array_equal(
            _compose_state_mapping(canonical_to_previous, previous_to_current),
            np.array([0, 2, 1]),
        )

    def test_rejects_non_permutation_mapping(self):
        with self.assertRaisesRegex(ValueError, "permutation"):
            _compose_state_mapping(np.array([0, 0]), np.array([0, 1]))

    def test_target_uses_only_source_observations_strictly_after_decision(self):
        dates = np.array(["2020-01-01", "2020-01-02", "2020-01-03", "2020-01-04"], dtype="datetime64[D]")
        changes = np.array([np.nan, 0.01, 0.02, 0.03])
        segments = np.array([1, 1, 1, 1])
        # First source observation is before 00:05 UTC and the remaining three are after it.
        source_times = np.array([
            np.datetime64("2020-01-01T00:00:00", "ns").astype("int64"),
            np.datetime64("2020-01-02T00:10:00", "ns").astype("int64"),
            np.datetime64("2020-01-03T00:10:00", "ns").astype("int64"),
            np.datetime64("2020-01-04T00:10:00", "ns").astype("int64"),
        ])
        series = SimpleNamespace(dates=dates, changes=changes, segments=segments)
        value, end_date = _target_return(series, "2020-01-01", 2, source_times)
        self.assertAlmostEqual(value, 0.03)
        self.assertEqual(end_date, "2020-01-03")

    def test_target_rejects_continuity_break(self):
        dates = np.array(["2020-01-01", "2020-01-02", "2020-01-03"], dtype="datetime64[D]")
        changes = np.array([np.nan, 0.01, 0.02])
        segments = np.array([1, 1, 2])
        source_times = np.array([
            np.datetime64("2020-01-01T00:00:00", "ns").astype("int64"),
            np.datetime64("2020-01-02T00:10:00", "ns").astype("int64"),
            np.datetime64("2020-01-03T00:10:00", "ns").astype("int64"),
        ])
        series = SimpleNamespace(dates=dates, changes=changes, segments=segments)
        value, end_date = _target_return(series, "2020-01-01", 2, source_times)
        self.assertTrue(np.isnan(value))
        self.assertIsNone(end_date)

    def test_profile_training_purges_targets_not_finished_before_oos(self):
        frame = __import__("pandas").DataFrame({
            "decision_date": ["2019-12-01", "2019-12-02", "2019-12-03"],
            "IMOEX__H5": [0.01, 0.02, 0.03],
            "IMOEX__H5__end_date": ["2019-12-06", "2019-12-07", "2019-12-08"],
            "IMOEX__source_anchor": ["a", "b", "c"],
        })
        selected = select_profile_training_observations(
            frame, "IMOEX", 5, "2019-12-08"
        )
        self.assertEqual(selected["decision_date"].dt.strftime("%Y-%m-%d").tolist(), [
            "2019-12-01", "2019-12-02"
        ])

    def test_profile_training_deduplicates_same_instrument_source_close(self):
        import pandas as pd
        frame = pd.DataFrame({
            "decision_date": ["2019-12-01", "2019-12-02", "2019-12-03"],
            "IMOEX__H5": [0.01, 0.02, 0.03],
            "IMOEX__H5__end_date": ["2019-12-05", "2019-12-06", "2019-12-07"],
            "IMOEX__source_anchor": ["same", "same", "new"],
        })
        selected = select_profile_training_observations(
            frame, "IMOEX", 5, "2019-12-08"
        )
        self.assertEqual(len(selected), 2)
        self.assertEqual(
            selected["decision_date"].dt.strftime("%Y-%m-%d").tolist(),
            ["2019-12-02", "2019-12-03"],
        )

    def test_period_boundaries_are_fixed(self):
        self.assertEqual(_period_label("2019-12-31"), "pre_2020")
        self.assertEqual(_period_label("2020-01-01"), "2020_2021")
        self.assertEqual(_period_label("2022-01-01"), "2022_2023")
        self.assertEqual(_period_label("2024-01-01"), "2024_onward")


if __name__ == "__main__":
    unittest.main()
