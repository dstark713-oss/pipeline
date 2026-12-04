from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.experiments.stock_picking.targets import build_targets


class TargetConstructionTests(unittest.TestCase):
    def setUp(self):
        self.calendar = pd.date_range("2024-01-01", periods=8, freq="B")
        self.panel = pd.DataFrame({
            "tradedate": [self.calendar[0], self.calendar[0]],
            "secid": ["AAA", "BBB"],
        })
        # BBB is deliberately absent from later PIT panel rows, but its future
        # prices remain available in the source history, as required for frozen cohorts.
        self.close = pd.DataFrame({
            "AAA": [100, 101, 102, 103, 104, 105, 106, 107],
            "BBB": [100, 99, 98, 97, 96, 95, 94, 93],
        }, index=self.calendar)

    def test_relative_rank_and_top20_direction(self):
        result = build_targets(self.panel, self.close, self.calendar, (5,))
        rows = result.set_index("secid")
        self.assertGreater(rows.loc["AAA", "target_relative_return"], 0)
        self.assertGreater(rows.loc["AAA", "target_future_percentile"], rows.loc["BBB", "target_future_percentile"])
        self.assertEqual(rows.loc["AAA", "target_future_top20"], 1)
        self.assertEqual(rows.loc["BBB", "target_future_top20"], 0)

    def test_cohort_member_retained_after_leaving_panel(self):
        result = build_targets(self.panel, self.close, self.calendar, (5,))
        self.assertEqual(set(result["secid"]), {"AAA", "BBB"})
        self.assertTrue(result["forward_log_return"].notna().all())

    def test_missing_intermediate_close_is_not_bridged(self):
        close = self.close.copy()
        close.loc[self.calendar[2], "BBB"] = np.nan
        result = build_targets(self.panel, close, self.calendar, (5,))
        bbb = result.loc[result["secid"].eq("BBB")].iloc[0]
        self.assertTrue(pd.isna(bbb["forward_log_return"]))
        self.assertEqual(bbb["outcome_status"], "missing_or_invalid_close_in_path")
        self.assertEqual(int(bbb["cohort_size"]), 2)
        self.assertEqual(int(bbb["valid_outcome_count"]), 1)

    def test_out_of_range_outcome_is_preserved(self):
        result = build_targets(self.panel, self.close, self.calendar, (20,))
        self.assertEqual(len(result), 2)
        self.assertTrue(result["forward_log_return"].isna().all())
        self.assertTrue(result["outcome_status"].eq("horizon_out_of_range").all())

    def test_top20_tie_break_is_deterministic(self):
        close = self.close.copy()
        close.loc[self.calendar[5], "AAA"] = 100
        close.loc[self.calendar[5], "BBB"] = 100
        result = build_targets(self.panel, close, self.calendar, (5,))
        rows = result.set_index("secid")
        # For a two-name cohort ceil(20% * 2) = 1; SECID breaks exact ties.
        self.assertEqual(rows.loc["AAA", "target_future_top20"], 1)
        self.assertEqual(rows.loc["BBB", "target_future_top20"], 0)


if __name__ == "__main__":
    unittest.main()
