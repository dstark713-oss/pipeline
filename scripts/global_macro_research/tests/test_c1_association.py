from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.c1_association import (
    _association_results,
    _bootstrap_spearman,
    _bootstrap_summary,
    _bootstrap_rho_difference,
    _holm,
    _own_history_diagnostics,
    _regime_stability,
    _temporal_stability,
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

    def test_bootstrap_summary_excludes_nonfinite_replicates(self):
        result = _bootstrap_summary(
            0.10,
            np.asarray([0.05, np.nan, 0.15, 0.10]),
            np.asarray([5, 4, 6, 5]),
        )
        self.assertEqual(result["bootstrap_valid"], 3)
        self.assertAlmostEqual(result["p_value"], 0.25)
        self.assertTrue(np.isfinite(result["ci95_low"]))
        self.assertTrue(np.isfinite(result["ci95_high"]))

    def test_regime_difference_uses_only_finite_paired_replicates(self):
        rng = np.random.default_rng(77)
        pre_x = rng.normal(size=120)
        pre_y = 0.3 * pre_x + rng.normal(size=120)
        post_x = np.full(120, np.nan)
        post_y = np.full(120, np.nan)
        post_x[:24] = rng.normal(size=24)
        post_y[:24] = 0.5 * post_x[:24] + rng.normal(size=24)
        result = _bootstrap_rho_difference(
            pre_x, pre_y, post_x, post_y,
            repetitions=200, block_length=20, seed=41,
        )
        self.assertGreater(result["bootstrap_valid"], 0)
        self.assertLess(result["bootstrap_valid"], 200)
        self.assertTrue(np.isfinite(result["delta_ci95_low"]))
        self.assertTrue(np.isfinite(result["delta_ci95_high"]))
        self.assertTrue(np.isfinite(result["delta_p_value"]))

    def test_regime_difference_handles_too_short_regime_timeline(self):
        rng = np.random.default_rng(91)
        pre_x = rng.normal(size=160)
        pre_y = 0.4 * pre_x + rng.normal(size=160)
        post_x = rng.normal(size=30)
        post_y = 0.4 * post_x + rng.normal(size=30)
        result = _bootstrap_rho_difference(
            pre_x, pre_y, post_x, post_y,
            repetitions=100, block_length=20, seed=17,
        )
        self.assertEqual(result["bootstrap_valid"], 0)
        self.assertTrue(np.isnan(result["delta_ci95_low"]))
        self.assertTrue(np.isnan(result["delta_ci95_high"]))
        self.assertTrue(np.isnan(result["delta_p_value"]))

    def test_bootstrap_preserves_missingness_on_full_timeline(self):
        rng = np.random.default_rng(31)
        x = rng.normal(size=240)
        y = 0.4 * x + rng.normal(size=240)
        valid = np.ones(240, dtype=bool)
        valid[70:130] = False
        result = _bootstrap_spearman(
            x, y, repetitions=100, block_length=20, seed=19, valid_mask=valid
        )
        self.assertEqual(result["bootstrap_valid"], 100)
        self.assertLess(result["bootstrap_effective_n_median"], len(x))
        self.assertLess(result["bootstrap_effective_n_p90"], len(x))
        self.assertGreaterEqual(result["bootstrap_effective_n_min"], 0)

    def test_annual_stability_keeps_chronological_years(self):
        series, dates = self.make_series(n=900)
        panel = build_c1_panel(series, dates)
        stability = _temporal_stability(panel)
        annual = stability.loc[
            stability.diagnostic.eq("calendar_year")
            & stability.target_instrument.eq("IMOEX")
            & stability.predictor_instrument.eq("SP500_INDEX")
            & stability.horizon.eq(1)
        ]
        self.assertGreaterEqual(annual.year.nunique(), 2)
        self.assertEqual(list(annual.year), sorted(annual.year.tolist()))
        self.assertIn("sample_warning", annual.columns)

    def test_regime_pre_sample_does_not_cross_cutoff(self):
        series, dates = self.make_series(n=1800)
        panel = build_c1_panel(series, dates)
        regime = _regime_stability(
            panel, repetitions=20, seed=23, block_lengths=(10,)
        )
        row = regime.loc[
            regime.target_instrument.eq("IMOEX")
            & regime.predictor_instrument.eq("SP500_INDEX")
            & regime.horizon.eq(20)
            & regime.event_cutoff.eq("2022-01-01")
            & regime.bootstrap_block_length.eq(10)
        ].iloc[0]
        self.assertLess(row.pre_last_target_end_date, "2022-01-01")
        self.assertGreaterEqual(row.post_first_decision_date, "2022-01-01")
        self.assertGreater(row.n_pre, 0)
        self.assertGreater(row.n_post, 0)

    def test_association_reports_predictor_age_tail(self):
        series, dates = self.make_series(n=180)
        panel = build_c1_panel(series, dates)
        results = _association_results(panel, repetitions=20, block_length=10, seed=5)
        row = results.loc[
            results.target_instrument.eq("IMOEX")
            & results.predictor_instrument.eq("SP500_INDEX")
            & results.horizon.eq(1)
        ].iloc[0]
        self.assertIn("p90_predictor_age_days", results.columns)
        self.assertIn("max_predictor_age_days", results.columns)
        self.assertGreaterEqual(row.max_predictor_age_days, row.p90_predictor_age_days)
        self.assertGreaterEqual(row.p90_predictor_age_days, row.median_predictor_age_days)

    def test_own_history_diagnostics_are_present_and_separate(self):
        series, dates = self.make_series(n=180)
        panel = build_c1_panel(series, dates)
        result = _own_history_diagnostics(panel)
        self.assertEqual(set(result.feature), {"own_return_1", "own_return_5", "own_return_20"})
        self.assertEqual(set(result.horizon), {1, 5, 20})
        self.assertIn("spearman_rho", result.columns)
        self.assertTrue((result.n >= 0).all())


if __name__ == "__main__":
    unittest.main()
