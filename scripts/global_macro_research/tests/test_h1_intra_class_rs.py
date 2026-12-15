from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h1_intra_class_rs import CLASSES, evaluate_intra_class


ALL_IDS = tuple(iid for members in CLASSES.values() for iid in members)


class H1IntraClassRSTests(unittest.TestCase):
    def make_panel(self):
        rows = []
        for j, iid in enumerate(ALL_IDS):
            rows.append({
                "decision_date": pd.Timestamp("2025-01-02"),
                "instrument_id": iid,
                "feature_eligible": True,
                "rs20": float(j + 1),
                "future_return_h20": float(j) / 100.0,
            })
        return pd.DataFrame(rows)

    def test_selects_exactly_one_highest_rs20_per_class(self):
        panel = self.make_panel()
        daily, selected = evaluate_intra_class(panel)
        self.assertEqual(len(daily), len(CLASSES))
        self.assertEqual(len(selected), len(CLASSES))
        for class_name, members in CLASSES.items():
            row = selected.loc[selected.class_name.eq(class_name)].iloc[0]
            self.assertIn(row.instrument_id, members)
            expected = panel.loc[panel.instrument_id.isin(members)].sort_values("rs20").iloc[-1].instrument_id
            self.assertEqual(row.instrument_id, expected)
        rates_fx = selected.loc[selected.class_name.eq("rates_fx")].iloc[0]
        self.assertIn(rates_fx.instrument_id, ("RGBI", "CNYRUB_TOM"))

    def test_top_score_tie_abstains_without_ticker_order_break(self):
        panel = self.make_panel()
        members = CLASSES["crypto"]
        panel.loc[panel.instrument_id.eq(members[0]), "rs20"] = 100.0
        panel.loc[panel.instrument_id.eq(members[1]), "rs20"] = 100.0
        daily, selected = evaluate_intra_class(panel)
        crypto = daily.loc[daily.class_name.eq("crypto")].iloc[0]
        self.assertTrue(bool(crypto.selection_tie))
        # pandas normalizes None in a mixed scalar column to NaN; test missingness,
        # not Python object identity, to validate the abstention contract.
        self.assertTrue(pd.isna(crypto.selected_instrument))
        self.assertEqual(selected.loc[~selected.class_name.eq("crypto")].shape[0], 3)

    def test_future_tie_gets_fractional_hit_credit(self):
        panel = self.make_panel()
        members = CLASSES["crypto"]
        panel.loc[panel.instrument_id.eq(members[0]), "rs20"] = 100.0
        panel.loc[panel.instrument_id.eq(members[1]), "rs20"] = 50.0
        panel.loc[panel.instrument_id.isin(members), "future_return_h20"] = 0.1
        daily, _ = evaluate_intra_class(panel)
        crypto = daily.loc[daily.class_name.eq("crypto")].iloc[0]
        self.assertEqual(crypto.top1_hit_rate, 0.5)
        self.assertTrue(bool(crypto.future_top_tie))


if __name__ == "__main__":
    unittest.main()
