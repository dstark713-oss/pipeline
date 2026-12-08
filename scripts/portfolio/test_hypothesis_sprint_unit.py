from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.portfolio.run_hypothesis_sprint import (
    _cooldown_events,
    _expanding_bottom_decile,
    _hac_difference,
    _panel_daily_returns,
)


class UnifiedHypothesisSprintTests(unittest.TestCase):
    def test_expanding_bottom_decile_uses_only_prior_observations(self):
        dates = pd.bdate_range("2020-01-01", periods=254)
        values = pd.Series([-0.001] * 253 + [-0.05], index=dates)
        threshold, extreme = _expanding_bottom_decile(values, warmup=252)
        self.assertTrue(np.isnan(threshold.iloc[251]))
        self.assertFalse(bool(extreme.iloc[251]))
        self.assertTrue(bool(extreme.iloc[253]))
        self.assertLess(float(values.iloc[253]), float(threshold.iloc[253]))

    def test_event_cooldown_deduplicates_adjacent_extreme_states(self):
        flags = pd.Series([False, True, True, False, True, False, False, True, False, False,
                           False, False, False, False, False, False, False, False, False, False,
                           False, False, True])
        events = _cooldown_events(flags, cooldown=20)
        self.assertEqual(list(np.flatnonzero(events.to_numpy())), [1, 22])

    def test_hac_difference_recovers_mean_difference(self):
        values = np.array([0.03, 0.02, -0.01, 0.00, 0.02, -0.02, 0.04, -0.01])
        group_a = np.array([1, 1, 0, 0, 1, 0, 1, 0], dtype=bool)
        group_b = np.array([0, 0, 1, 1, 0, 1, 0, 1], dtype=bool)
        result = _hac_difference(values, group_a, group_b)
        expected = values[group_a].mean() - values[group_b].mean()
        self.assertAlmostEqual(result["difference"], expected)
        self.assertGreater(result["n_a"], 1)
        self.assertGreater(result["n_b"], 1)

    def test_panel_return_uses_previous_session_membership(self):
        dates = pd.bdate_range("2020-01-01", periods=3)
        names = [f"SEC{i:02d}" for i in range(50)]
        rows = []
        for date in dates[:2]:
            for name in names:
                rows.append({"tradedate": date, "secid": name})
        panel = pd.DataFrame(rows)
        close = pd.DataFrame(
            np.array([[100.0] * 50, [101.0] * 50, [102.01] * 50]),
            index=dates, columns=names,
        )
        result = _panel_daily_returns(panel, close, dates)
        self.assertTrue(np.isnan(result.loc[dates[0], "panel_return"]))
        self.assertAlmostEqual(result.loc[dates[1], "panel_return"], np.log(1.01))
        self.assertAlmostEqual(result.loc[dates[2], "panel_return"], np.log(1.01))
        self.assertAlmostEqual(result.loc[dates[2], "coverage"], 1.0)
        self.assertEqual(int(result.loc[dates[1], "valid_names"]), 50)
        self.assertEqual(int(result.loc[dates[1], "cohort_n"]), 50)
        self.assertEqual(int(result.loc[dates[2], "valid_names"]), 50)


if __name__ == "__main__":
    unittest.main()
