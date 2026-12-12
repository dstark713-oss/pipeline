from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.c1_association import (
    _bootstrap_spearman,
    _holm,
    build_c1_panel,
)
from scripts.global_macro_research.volatility.data import InstrumentSeries


SERIES_IDS = ("IMOEX", "RGBI", "SP500_INDEX", "VIX", "CNYRUB_TOM")


class C1AssociationTests(unittest.TestCase):
    def make_series(self, n: int = 180):
        dates = np.arange(
            np.datetime64("2020-01-01"),
            np.datetime64("2020-01-01") + np.timedelta64(n, "D"),
        )
        result = {}
        for j, iid in enumerate(SERIES_IDS):
            returns = np.full(n, np.nan)
            base = np.sin(np.arange(n) / 7.0 + j) * 0.001 + 0.0001 * (j + 1)
            returns[1:] = base[1:]
            closes = np.ones(n) * (100 + j)
            for k in range(1, n):
                closes[k] = closes[k - 1] * np.exp(returns[k])
            result[iid] = InstrumentSeries(
                iid, dates, closes, np.zeros(n, dtype=int), returns,
                np.full(n, "USABLE", dtype=object),
            )
        return result, dates

    def test_features_are_strictly_prior_and_targets_are_forward(self):
        series, dates = self.make_series()
        panel = build_c1_panel(series, dates)
        row = panel.loc[
            panel.target_instrument.eq("IMOEX")
            & panel.predictor_instrument.eq("SP500_INDEX")
            & panel.decision_date.eq(pd.Timestamp(dates[70]))
        ].iloc[0]
        self.assertEqual(row.target_source_close_date, pd.Timestamp(dates[69]))
        self.assertEqual(row.predictor_source_close_date, pd.Timestamp(dates[69]))
        self.assertLess(row.predictor_source_close_date, row.decision_date)
        self.assertEqual(row.target_end_close_date_h1, pd.Timestamp(dates[70]))
        self.assertAlmostEqual(row.own_return_1, series["IMOEX"].returns[69], places=12)
        self.assertAlmostEqual(
            row.own_return_5, float(np.sum(series["IMOEX"].returns[65:70])), places=12
        )
        self.assertAlmostEqual(
            row.future_return_h5,
            float(np.sum(series["IMOEX"].returns[70:75])),
            places=12,
        )

    def test_target_is_invalidated_by_continuity_break(self):
        series, dates = self.make_series()
        original = series["IMOEX"]
        segments = original.segments.copy()
        segments[73:] = 1
        series["IMOEX"] = InstrumentSeries(
            original.instrument_id, original.dates, original.closes,
            segments, original.returns, original.statuses,
        )
        panel = build_c1_panel(series, dates)
        row = panel.loc[
            panel.target_instrument.eq("IMOEX")
            & panel.predictor_instrument.eq("SP500_INDEX")
            & panel.decision_date.eq(pd.Timestamp(dates[70]))
        ].iloc[0]
        self.assertEqual(row.target_status_h5, "CONTINUITY_BREAK_OR_INVALID_RETURN")
        self.assertTrue(np.isnan(row.future_return_h5))

    def test_duplicate_target_close_states_are_removed(self):
        series, dates = self.make_series()
        # Insert a calendar decision date after the last target close but before its next close.
        extra = np.asarray([dates[70] + np.timedelta64(1, "D")], dtype="datetime64[D]")
        decisions = np.sort(np.concatenate([dates, extra]))
        panel = build_c1_panel(series, decisions)
        target_rows = panel.loc[
            panel.target_instrument.eq("IMOEX")
            & panel.predictor_instrument.eq("SP500_INDEX")
        ]
        self.assertEqual(target_rows.target_source_close_date.nunique(), len(target_rows))

    def test_holm_uses_fixed_family_size(self):
        adjusted = _holm([0.01, np.nan, 0.02, np.nan, 0.04, 0.03], family_size=6)
        self.assertAlmostEqual(adjusted[0], 0.06)
        self.assertTrue(np.isnan(adjusted[1]))
        self.assertAlmostEqual(adjusted[2], 0.10)
        self.assertEqual(len(adjusted), 6)

    def test_block_bootstrap_is_reproducible(self):
        rng = np.random.default_rng(7)
        x = rng.normal(size=160)
        y = 0.35 * x + rng.normal(size=160)
        a = _bootstrap_spearman(x, y, repetitions=30, block_length=20, seed=13)
        b = _bootstrap_spearman(x, y, repetitions=30, block_length=20, seed=13)
        self.assertEqual(a, b)
        self.assertTrue(np.isfinite(a["ci95_low"]))
        self.assertTrue(np.isfinite(a["ci95_high"]))
        self.assertLessEqual(a["ci95_low"], a["ci95_high"])


if __name__ == "__main__":
    unittest.main()
