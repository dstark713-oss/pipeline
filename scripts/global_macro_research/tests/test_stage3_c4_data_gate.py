from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage3_c4_common import (
    ASSET_IDS,
    _ewma_variance_path,
    _overlap_cluster_count,
    _pooled_initial_variance,
    add_causal_ewma_scales,
    build_c4_target_panel,
    build_fold_support,
)
from scripts.global_macro_research.volatility.data import InstrumentSeries
from scripts.global_macro_research.volatility.h3b import _ewma_forecast


class Stage3C4DataGateTests(unittest.TestCase):
    def make_series(self, n: int = 120):
        dates = np.arange(
            np.datetime64("2020-01-01"),
            np.datetime64("2020-01-01") + np.timedelta64(n, "D"),
        )
        series = {}
        for j, iid in enumerate(ASSET_IDS):
            returns = np.full(n, np.nan, dtype=float)
            returns[1:] = (j + 1) * 0.0005
            closes = np.ones(n, dtype=float) * (100.0 + j)
            for k in range(1, n):
                closes[k] = closes[k - 1] * np.exp(returns[k])
            series[iid] = InstrumentSeries(
                iid,
                dates,
                closes,
                np.zeros(n, dtype=int),
                returns,
                np.full(n, "USABLE", dtype=object),
            )
        return series, dates

    def test_target_panel_uses_next_h_log_returns(self):
        series, dates = self.make_series()
        panel = build_c4_target_panel(series, dates)
        row = panel.loc[
            panel["instrument_id"].eq(ASSET_IDS[0])
            & panel["decision_date"].eq(pd.Timestamp(dates[50]))
        ].iloc[0]
        self.assertEqual(row["target_status_h5"], "OK")
        self.assertEqual(row["target_status_h20"], "OK")
        self.assertAlmostEqual(row["target_return_h5"], 5 * 0.0005)
        self.assertAlmostEqual(row["target_return_h20"], 20 * 0.0005)
        self.assertLess(row["source_close_date"], row["target_end_close_date_h5"])

    def test_target_panel_rejects_forward_path_crossing_continuity_break(self):
        series, dates = self.make_series()
        original = series[ASSET_IDS[0]]
        segments = original.segments.copy()
        segments[53:] = 1
        series[ASSET_IDS[0]] = InstrumentSeries(
            original.instrument_id,
            original.dates,
            original.closes,
            segments,
            original.returns,
            original.statuses,
        )
        panel = build_c4_target_panel(series, dates)
        row = panel.loc[
            panel["instrument_id"].eq(ASSET_IDS[0])
            & panel["decision_date"].eq(pd.Timestamp(dates[50]))
        ].iloc[0]
        self.assertEqual(row["target_status_h5"], "CONTINUITY_BREAK")
        self.assertTrue(np.isnan(row["target_return_h5"]))

    def test_vectorized_ewma_path_matches_h3b_forecast(self):
        returns = np.asarray([0.01, -0.02, 0.015, np.nan, 0.004, -0.003])
        initial = 0.0002
        path = _ewma_variance_path(returns, initial)
        forecast, status = _ewma_forecast(returns, initial, 5)
        self.assertEqual(status, "OK")
        last_finite = np.flatnonzero(np.isfinite(returns))[-1]
        self.assertAlmostEqual(forecast / 5.0, path[last_finite], places=14)

    def test_pooled_initial_variance_uses_only_returns_before_cutoff(self):
        series, dates = self.make_series()
        cutoff = pd.Timestamp(dates[60])
        baseline = _pooled_initial_variance(series, cutoff)
        for iid in ASSET_IDS:
            original = series[iid]
            returns = original.returns.copy()
            returns[60:] = 10.0
            series[iid] = InstrumentSeries(
                original.instrument_id,
                original.dates,
                original.closes,
                original.segments,
                returns,
                original.statuses,
            )
        changed_future = _pooled_initial_variance(series, cutoff)
        self.assertAlmostEqual(baseline, changed_future, places=16)

    def test_ewma_path_is_causal_to_future_return_changes(self):
        returns_a = np.asarray([0.01, -0.02, 0.015, 0.004, -0.003])
        returns_b = returns_a.copy()
        returns_b[4] = 0.50
        path_a = _ewma_variance_path(returns_a, 0.0002)
        path_b = _ewma_variance_path(returns_b, 0.0002)
        np.testing.assert_allclose(path_a[:4], path_b[:4], rtol=0, atol=0)
        self.assertNotEqual(path_a[4], path_b[4])

    def test_monthly_ewma_scale_uses_only_source_close_history(self):
        series, dates = self.make_series()
        decision_dates = dates[40:80]
        panel = build_c4_target_panel(series, decision_dates)
        scaled = add_causal_ewma_scales(panel, series, decision_dates)
        row = scaled.loc[
            scaled["instrument_id"].eq(ASSET_IDS[0])
            & scaled["decision_date"].eq(pd.Timestamp(dates[60]))
        ].iloc[0]
        self.assertEqual(row["ewma_status_h5"], "OK")
        self.assertEqual(row["ewma_status_h20"], "OK")
        self.assertTrue(np.isfinite(row["ewma_scale_h5"]))
        self.assertTrue(np.isfinite(row["standardized_loss_h20"]))

    def test_overlap_cluster_count_groups_only_overlapping_target_intervals(self):
        frame = pd.DataFrame({
            "target_start_close_date_h5": pd.to_datetime([
                "2020-01-01", "2020-01-03", "2020-01-07", "2020-02-01"
            ]),
            "target_end_close_date_h5": pd.to_datetime([
                "2020-01-05", "2020-01-07", "2020-01-09", "2020-02-05"
            ]),
        })
        self.assertEqual(_overlap_cluster_count(frame, 5), 3)

    def test_fold_support_purges_targets_ending_on_fold_start(self):
        records = []
        for iid in ASSET_IDS:
            records.extend([
                {
                    "decision_date": pd.Timestamp("2020-01-02"),
                    "instrument_id": iid,
                    "target_status_h5": "OK",
                    "target_end_close_date_h5": pd.Timestamp("2020-01-10"),
                    "target_start_close_date_h5": pd.Timestamp("2020-01-01"),
                    "standardized_loss_h5": -1.0,
                    "ewma_status_h5": "OK",
                },
                {
                    "decision_date": pd.Timestamp("2020-02-02"),
                    "instrument_id": iid,
                    "target_status_h5": "OK",
                    "target_end_close_date_h5": pd.Timestamp("2020-02-10"),
                    "target_start_close_date_h5": pd.Timestamp("2020-02-01"),
                    "standardized_loss_h5": -2.0,
                    "ewma_status_h5": "OK",
                },
                {
                    "decision_date": pd.Timestamp("2020-02-15"),
                    "instrument_id": iid,
                    "target_status_h5": "OK",
                    "target_end_close_date_h5": pd.Timestamp("2020-03-01"),
                    "target_start_close_date_h5": pd.Timestamp("2020-02-11"),
                    "standardized_loss_h5": -100.0,
                    "ewma_status_h5": "OK",
                },
            ])
        # The function also summarizes H20, so provide its required columns as invalid.
        for row in records:
            row.update({
                "target_status_h20": "NO_FUTURE_HORIZON",
                "target_end_close_date_h20": pd.NaT,
                "target_start_close_date_h20": pd.NaT,
                "standardized_loss_h20": np.nan,
                "ewma_status_h20": "NO_SCALE",
            })
        panel = pd.DataFrame(records)
        decisions = np.asarray(
            ["2020-01-01", "2020-02-01", "2020-03-01"], dtype="datetime64[D]"
        )
        folds, _ = build_fold_support(panel, decisions)
        march = folds.loc[
            folds["fold_month"].eq("2020-03")
            & folds["instrument_id"].eq(ASSET_IDS[0])
            & folds["horizon"].eq(5)
        ].iloc[0]
        self.assertEqual(march["train_rows"], 2)
        self.assertLess(march["threshold_u"], 0.0)
        self.assertNotEqual(march["threshold_u"], -100.0)

    def test_target_panel_preserves_all_ten_instruments(self):
        series, dates = self.make_series()
        panel = build_c4_target_panel(series, dates[50:70])
        self.assertEqual(set(panel["instrument_id"].unique()), set(ASSET_IDS))


if __name__ == "__main__":
    unittest.main()
