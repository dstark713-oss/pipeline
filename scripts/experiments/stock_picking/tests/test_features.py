from __future__ import annotations

import unittest
import numpy as np
import pandas as pd

from scripts.experiments.stock_picking.features import build_features


class FeatureConstructionTests(unittest.TestCase):
    def setUp(self):
        self.calendar = pd.date_range("2020-01-01", periods=270, freq="B")
        t = np.arange(len(self.calendar), dtype=float)
        daily = {
            "AAA": 0.0004 + 0.006 * np.sin(t / 4.7),
            "BBB": -0.0001 + 0.004 * np.cos(t / 7.3),
            "CCC": 0.0002 + 0.003 * np.sin(t / 2.9 + 1.1),
        }
        self.close = pd.DataFrame(index=self.calendar)
        for name, returns in daily.items():
            self.close[name] = 100.0 * np.exp(np.cumsum(returns))
        self.panel = pd.DataFrame([
            {"tradedate": date, "secid": name, "rank": rank}
            for date in self.calendar
            for rank, name in enumerate(("AAA", "BBB", "CCC"), start=1)
        ])

    def test_one_to_one_keys_ten_features_and_reference(self):
        result = build_features(self.panel, self.close, self.calendar)
        features = [c for c in result if c.startswith("feature_")]
        references = [c for c in result if c.startswith("reference_")]
        self.assertEqual(len(result), len(self.panel))
        self.assertFalse(result.duplicated(["formation_date", "secid"]).any())
        self.assertEqual(len(features), 10)
        self.assertEqual(references, ["reference_rs_240_60_rank"])

    def test_rank_values_are_bounded(self):
        result = build_features(self.panel, self.close, self.calendar)
        cols = [c for c in result if c.startswith("feature_") or c.startswith("reference_")]
        values = result[cols].to_numpy(dtype=float)
        values = values[np.isfinite(values)]
        self.assertTrue(((values >= 0.0) & (values <= 1.0)).all())

    def test_future_price_perturbation_does_not_change_past_features(self):
        date = self.calendar[-20]
        base = build_features(self.panel, self.close, self.calendar)
        changed = self.close.copy()
        changed.loc[changed.index > date, :] = changed.loc[changed.index > date, :].mul([1.4, 0.7, 1.2], axis=1)
        altered = build_features(self.panel, changed, self.calendar)
        cols = [c for c in base if c.startswith("feature_") or c.startswith("reference_")]
        left = base.loc[base.formation_date.eq(date)].sort_values("secid").reset_index(drop=True)
        right = altered.loc[altered.formation_date.eq(date)].sort_values("secid").reset_index(drop=True)
        pd.testing.assert_frame_equal(left[cols], right[cols])

    def test_missing_adjacent_close_invalidates_complete_windows(self):
        changed = self.close.copy()
        changed.loc[self.calendar[-2], "AAA"] = np.nan
        result = build_features(self.panel, changed, self.calendar)
        row = result.loc[result.formation_date.eq(self.calendar[-1]) & result.secid.eq("AAA")].iloc[0]
        self.assertTrue(pd.isna(row["feature_sigma_60_rank"]))
        self.assertTrue(pd.isna(row["feature_ret_block_0_5_rank"]))

    def test_future_panel_entrant_does_not_change_earlier_cross_section(self):
        cutoff = self.calendar[-31]
        baseline = build_features(self.panel, self.close, self.calendar)
        extra = pd.DataFrame({"tradedate": self.calendar[-30:], "secid": "ZZZ", "rank": 1})
        extended_panel = pd.concat([self.panel, extra], ignore_index=True)
        extended_close = self.close.assign(ZZZ=100.0 * np.exp(np.arange(len(self.calendar)) * 0.0003))
        extended = build_features(extended_panel, extended_close, self.calendar)
        cols = [c for c in baseline if c.startswith("feature_") or c.startswith("reference_")]
        a = baseline.loc[baseline.formation_date.eq(cutoff)].sort_values("secid").reset_index(drop=True)
        b = extended.loc[extended.formation_date.eq(cutoff) & extended.secid.ne("ZZZ")].sort_values("secid").reset_index(drop=True)
        pd.testing.assert_frame_equal(a[cols], b[cols])


if __name__ == "__main__":
    unittest.main()
