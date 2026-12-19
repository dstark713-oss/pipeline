from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.linear.data import InstrumentSeries, calculate_returns
from scripts.global_macro_research.h6.linear.features import (
    _exact_interval_alignment, _exact_weekend_alignment, _future_labels_vectorized, _registry_entry,
    _rolling, _sum, _tail_flags, _weekend_return,
    materialize_fold_interactions, precompute_features,
)


class FeaturePrimitiveTests(unittest.TestCase):
    def _series(self, iid="X", dates=None, segments=None, returns=None, closes=None):
        dates = np.asarray(dates or [f"2026-01-{i:02d}" for i in range(1, 6)], dtype="datetime64[D]")
        n = len(dates)
        return InstrumentSeries(
            iid, dates, np.asarray(closes or np.arange(100, 100+n), dtype=float),
            np.asarray(segments or [0]*n, dtype=int),
            np.asarray(returns or [np.nan] + [0.01]*(n-1), dtype=float),
        )



    def test_vectorized_future_label_matches_phase1_convention(self):
        series = self._series()
        values, end_dates, statuses = _future_labels_vectorized(
            series, np.asarray([0]), np.asarray([1]), 2
        )
        self.assertAlmostEqual(values[0], .02)
        self.assertEqual(str(end_dates[0]), "2026-01-03")
        self.assertEqual(statuses[0], "OK")

    def test_vectorized_future_label_rejects_continuity_gap(self):
        series = self._series(
            segments=[0, 0, 1, 1, 1],
            returns=[np.nan, .01, np.nan, .03, .04],
        )
        values, end_dates, statuses = _future_labels_vectorized(
            series, np.asarray([0]), np.asarray([1]), 2
        )
        self.assertTrue(np.isnan(values[0]))
        self.assertEqual(str(end_dates[0]), "2026-01-03")
        self.assertEqual(statuses[0], "CONTINUITY_BREAK_OR_INVALID_RETURN")

    def test_treasury_yield_changes_are_converted_to_basis_points(self):
        changes = calculate_returns(
            "US10Y",
            np.asarray([4.10, 4.11, 4.09]),
            np.asarray([0, 0, 0]),
        )
        np.testing.assert_allclose(changes[1:], [1.0, -2.0])

    def test_price_series_keep_log_return_convention(self):
        changes = calculate_returns(
            "SP500_INDEX",
            np.asarray([100.0, 101.0]),
            np.asarray([0, 0]),
        )
        self.assertAlmostEqual(changes[1], np.log(1.01))

    def test_rolling_sum_is_rowwise_and_segment_safe(self):
        values = np.asarray([np.nan, 1., 2., 3., 4.])
        segments = np.asarray([0, 0, 0, 0, 0])
        result = _rolling(values, segments, 2, _sum)
        self.assertTrue(np.isnan(result[1]))
        self.assertAlmostEqual(result[2], 3.0)
        self.assertAlmostEqual(result[4], 7.0)

    def test_rolling_window_does_not_cross_target_gap(self):
        values = np.asarray([np.nan, 1., 2., np.nan, 4., 5.])
        segments = np.asarray([0, 0, 0, 1, 1, 1])
        result = _rolling(values, segments, 2, _sum)
        self.assertTrue(np.isnan(result[3]))
        self.assertTrue(np.isnan(result[4]))
        self.assertAlmostEqual(result[5], 9.0)

    def test_external_alignment_requires_exact_interval(self):
        target = self._series()
        source = self._series(
            dates=["2026-01-01", "2026-01-02", "2026-01-04", "2026-01-05", "2026-01-06"],
            returns=[np.nan, .1, .2, .3, .4],
        )
        aligned, source_segments = _exact_interval_alignment(target, source)
        self.assertAlmostEqual(aligned[1], .1)
        self.assertTrue(np.isnan(aligned[2]))
        self.assertTrue(np.isnan(aligned[3]))
        self.assertAlmostEqual(aligned[4], .3)
        self.assertEqual(source_segments[1], 0)

    def test_external_rolling_window_respects_source_segment(self):
        target_segments = np.zeros(5, dtype=int)
        source_segments = np.asarray([-1, 0, 1, 1, 1])
        aligned = np.asarray([np.nan, .1, .2, .3, .4])
        result = _rolling(aligned, target_segments, 2, _sum, source_segments)
        self.assertTrue(np.isnan(result[2]))
        self.assertAlmostEqual(result[3], .5)
        self.assertAlmostEqual(result[4], .7)

    def test_tail_threshold_excludes_current_return(self):
        returns = np.asarray([np.nan] + [.001]*252 + [1.0, .001, .001])
        segments = np.zeros(len(returns), dtype=int)
        lower, upper = _tail_flags(returns, segments)
        self.assertTrue(np.isnan(upper[252]))
        self.assertEqual(upper[253], 1.0)
        self.assertEqual(lower[253], 0.0)


    def test_feature_registry_preserves_treasury_source_id_and_units(self):
        entry = _registry_entry("SP500_INDEX", "ext_US10Y_cum_change_bps_5")
        self.assertEqual(entry["source_instrument_id"], "US10Y")
        self.assertIn("basis-point", entry["formula"])
        self.assertEqual(entry["eda_heading"], "Cross-asset dependence; Lead/lag scan")
        self.assertEqual(entry["status"], "ACCEPTED")


    def test_mean_absolute_to_rms_feature_matches_registered_formula(self):
        dates = np.arange("2025-01-01", "2026-02-05", dtype="datetime64[D]")
        n = len(dates)
        returns = np.full(n, np.nan)
        returns[1:] = np.where(np.arange(1, n) % 2, .01, -.02)
        closes = np.exp(np.cumsum(np.nan_to_num(returns))) * 100.0
        segments = np.zeros(n, dtype=int)
        series = {
            iid: InstrumentSeries(iid, dates, closes.copy(), segments.copy(), returns.copy())
            for iid in ("CNYRUB_TOM", "BRENT_FUT_YAHOO", "RGBI")
        }
        features = precompute_features("CNYRUB_TOM", series)
        window = returns[1:64]
        expected = np.mean(np.abs(window)) / np.sqrt(np.mean(window ** 2))
        self.assertAlmostEqual(features["l2_mean_abs_to_rms_63"][63], expected)


    def test_cross_crypto_weekend_feature_requires_same_interval(self):
        dates = ["2026-01-02", "2026-01-04", "2026-01-05"]
        target = self._series(dates=dates, closes=[100., 102., 103.])
        source = self._series(dates=dates, closes=[100., 110., 111.])
        aligned = _exact_weekend_alignment(target, source)
        self.assertAlmostEqual(aligned[1], np.log(1.1))
        self.assertTrue(np.isnan(aligned[2]))


    def test_interaction_q75_is_fitted_on_train_only(self):
        own_col = "__l2_interaction_X_own_abs"
        ext_col = "__l2_interaction_X_external"
        train = pd.DataFrame({
            own_col: [1., 2., 3., 4.],
            ext_col: [10., 20., 30., 40.],
        })
        test = pd.DataFrame({
            own_col: [100., 3.],
            ext_col: [50., 30.],
        })
        train_out, test_out, thresholds = materialize_fold_interactions(
            train, test, ["l2_interaction_X"]
        )
        self.assertAlmostEqual(thresholds["l2_interaction_X"], 3.25)
        np.testing.assert_allclose(
            train_out["l2_interaction_X"].to_numpy(), [0., 0., 0., 40.]
        )
        np.testing.assert_allclose(
            test_out["l2_interaction_X"].to_numpy(), [50., 0.]
        )

    def test_weekend_return_is_separate_friday_to_sunday(self):
        series = self._series(
            dates=["2026-01-02", "2026-01-04", "2026-01-05"],
            closes=[100., 102., 103.],
            returns=[np.nan, .02, .01],
        )
        weekend = _weekend_return(series)
        self.assertAlmostEqual(weekend[1], np.log(1.02))
        self.assertTrue(np.isnan(weekend[2]))


if __name__ == "__main__":
    unittest.main()
