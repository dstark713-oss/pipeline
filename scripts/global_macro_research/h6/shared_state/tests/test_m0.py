from __future__ import annotations

import unittest
from types import SimpleNamespace

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.availability import assess_freshness
from scripts.global_macro_research.h6.shared_state.coordinates import (
    BLOCKS, _slope_coordinates, _window_change, fit_robust_scaler, transform_block_coordinates,
)
from scripts.global_macro_research.h6.shared_state.availability import availability_summary
from scripts.global_macro_research.h6.shared_state.data import InstrumentSeries, PanelInputs, TARGET_IDS, MACRO_IDS
from scripts.global_macro_research.h6.shared_state.diagnose_coverage import _common_history_start


class FreshnessTests(unittest.TestCase):
    def test_previous_calendar_day_is_fresh(self):
        status, age = assess_freshness("SP500_INDEX", "2026-01-06", "2026-01-05", {})
        self.assertEqual(status, "FRESH")
        self.assertEqual(age, 1)

    def test_weekend_closure_is_not_staleness(self):
        states = {
            ("SP500_INDEX", "2026-01-03"): "CLOSED_WEEKEND",
            ("SP500_INDEX", "2026-01-04"): "CLOSED_WEEKEND",
        }
        status, age = assess_freshness("SP500_INDEX", "2026-01-05", "2026-01-02", states)
        self.assertEqual(status, "CALENDAR_CLOSED")
        self.assertEqual(age, 3)

    def test_unknown_weekday_is_not_assumed_holiday(self):
        states = {
            ("IMOEX", "2026-01-03"): "CLOSED_WEEKEND",
            ("IMOEX", "2026-01-04"): "CLOSED_WEEKEND",
            ("IMOEX", "2026-01-05"): "NO_OBSERVATION_UNRESOLVED",
        }
        status, _ = assess_freshness("IMOEX", "2026-01-06", "2026-01-02", states)
        self.assertEqual(status, "FRESHNESS_UNVERIFIED")

    def test_crypto_missing_calendar_day_is_unverified(self):
        status, _ = assess_freshness("BTCUSDT_SPOT", "2026-01-05", "2026-01-02", {})
        self.assertEqual(status, "FRESHNESS_UNVERIFIED")


class AvailabilitySummaryTests(unittest.TestCase):
    def test_horizon_completeness_is_separate_from_all_window_completeness(self):
        from scripts.global_macro_research.h6.shared_state.data import TARGET_IDS

        row = {"decision_date": "2026-01-01"}
        for iid in TARGET_IDS:
            for window in (1, 5, 20, 60):
                row[f"{iid}__h{window}"] = 0.1 if window == 5 else np.nan
        for iid in ("DXY", "US10Y", "US5Y", "US13W"):
            for window in (5, 20):
                row[f"{iid}__h{window}"] = 0.1
        row["US10Y_US5Y_SLOPE__level"] = 1.0
        row["US10Y_US5Y_SLOPE__h5"] = 0.1
        row["US10Y_US5Y_SLOPE__h20"] = 0.1

        result = availability_summary(pd.DataFrame([row])).iloc[0]
        self.assertTrue(result["complete_target_coordinates_h5"])
        self.assertFalse(result["complete_target_coordinates_h20"])
        self.assertTrue(result["complete_input_vector_h5"])
        self.assertFalse(result["complete_input_vector_h20"])
        self.assertFalse(result["complete_input_vector_all_windows"])


class WindowTests(unittest.TestCase):
    def _series(self, iid, closes, segments, changes):
        n = len(closes)
        dates = np.arange("2026-01-01", f"2026-01-{n+1:02d}", dtype="datetime64[D]")
        return InstrumentSeries(
            iid, dates, np.asarray([f"t{i}" for i in range(n)], dtype=object),
            np.asarray(closes, dtype=float), np.asarray(segments, dtype=int),
            np.asarray(changes, dtype=float),
        )

    def test_cumulative_window_uses_only_trailing_changes(self):
        series = self._series("SP500_INDEX", [100, 101, 102, 103], [0, 0, 0, 0],
                              [np.nan, .01, .02, .03])
        self.assertAlmostEqual(_window_change(series, 3, 2), .05)

    def test_cumulative_window_rejects_continuity_gap(self):
        series = self._series("SP500_INDEX", [100, 101, 102, 103], [0, 0, 1, 1],
                              [np.nan, .01, np.nan, .03])
        self.assertTrue(np.isnan(_window_change(series, 3, 2)))

    def test_treasury_changes_are_bps_scaled(self):
        series = self._series("US10Y", [40.0, 40.1, 40.3], [0, 0, 0],
                              [np.nan, 1.0, 2.0])
        self.assertAlmostEqual(_window_change(series, 2, 2), 3.0)


class SlopePitTests(unittest.TestCase):
    def test_slope_uses_latest_common_date_at_or_before_pit_anchor(self):
        dates = np.arange("2026-01-01", "2026-01-11", dtype="datetime64[D]")
        source_times = np.asarray([f"t{i}" for i in range(len(dates))], dtype=object)
        segments = np.zeros(len(dates), dtype=int)
        ten_closes = np.asarray([40.0 + i * 0.1 for i in range(len(dates))])
        five_closes = np.asarray([38.0 + i * 0.05 for i in range(len(dates))])
        ten = InstrumentSeries("US10Y", dates, source_times, ten_closes, segments, np.r_[np.nan, np.diff(ten_closes) * 10])
        five = InstrumentSeries("US5Y", dates, source_times, five_closes, segments, np.r_[np.nan, np.diff(five_closes) * 10])
        anchor_index = 7
        anchor = str(dates[anchor_index])
        decision_date = "2026-01-09"
        feature_rows = {
            (decision_date, "US10Y"): {
                "source_observation_date": anchor,
                "feature_close": ten_closes[anchor_index],
            },
            (decision_date, "US5Y"): {
                "source_observation_date": anchor,
                "feature_close": five_closes[anchor_index],
            },
        }
        inputs = PanelInputs(
            processed_metadata={}, decision_metadata={},
            decision_dates=np.asarray([decision_date], dtype="datetime64[D]"),
            series={"US10Y": ten, "US5Y": five}, feature_rows=feature_rows,
            calendar_states={},
        )
        level, h5, h20, status = _slope_coordinates(inputs, decision_date)
        self.assertEqual(status, "OK")
        slopes = (ten_closes - five_closes) * 10.0
        self.assertAlmostEqual(level, slopes[anchor_index])
        self.assertAlmostEqual(h5, slopes[anchor_index] - slopes[anchor_index - 5])
        self.assertTrue(np.isnan(h20))


class ScalingTests(unittest.TestCase):
    def _frame(self, n=8):
        data = {}
        ids = (
            "IMOEX", "RGBI", "CNYRUB_TOM", "SP500_INDEX", "NASDAQ100_INDEX",
            "BTCUSDT_SPOT", "ETHUSDT_SPOT", "BRENT_FUT_YAHOO",
            "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO", "DXY", "US10Y", "US5Y", "US13W",
        )
        for j, iid in enumerate(ids):
            windows = (1, 5, 20, 60) if iid not in {"DXY", "US10Y", "US5Y", "US13W"} else (5, 20)
            for window in windows:
                data[f"{iid}__h{window}"] = np.arange(n, dtype=float) * (j + 1) + j
        data["US10Y_US5Y_SLOPE__level"] = np.arange(n, dtype=float) * 1.5
        data["US10Y_US5Y_SLOPE__h5"] = np.arange(n, dtype=float) * 2
        data["US10Y_US5Y_SLOPE__h20"] = np.arange(n, dtype=float) * 3
        return pd.DataFrame(data)

    def test_scaler_is_fitted_only_on_supplied_train_rows(self):
        train = self._frame(8)
        scaler = fit_robust_scaler(train)
        self.assertEqual(scaler.medians["SP500_INDEX__h5"], 17.0)
        self.assertTrue(scaler.valid["SP500_INDEX__h5"])

    def test_pair_aggregation_preserves_signed_and_absolute_spread(self):
        train = self._frame(8)
        scaler = fit_robust_scaler(train)
        transformed = transform_block_coordinates(train.iloc[[4]], scaler)
        first = transformed["z__SP500_INDEX__h1"].iloc[0]
        second = transformed["z__NASDAQ100_INDEX__h1"].iloc[0]
        self.assertAlmostEqual(
            transformed["pair__US_EQUITIES__signed_spread__h1"].iloc[0], first - second
        )
        self.assertAlmostEqual(
            transformed["pair__US_EQUITIES__absolute_spread__h1"].iloc[0], abs(first - second)
        )
        self.assertAlmostEqual(
            transformed["block__US_EQUITIES__h1"].iloc[0], (first + second) / 2
        )

    def test_cross_block_uses_eight_equal_block_votes(self):
        train = self._frame(8)
        scaler = fit_robust_scaler(train)
        transformed = transform_block_coordinates(train.iloc[[4]], scaler)
        block_cols = [f"block__{name}__h1" for name in BLOCKS]
        expected = np.median(transformed[block_cols].to_numpy(dtype=float), axis=1)[0]
        self.assertAlmostEqual(transformed["cross_block_median__h1"].iloc[0], expected)

    def test_zero_iqr_makes_coordinate_unavailable(self):
        train = self._frame(8)
        train["SP500_INDEX__h1"] = 1.0
        scaler = fit_robust_scaler(train)
        self.assertFalse(scaler.valid["SP500_INDEX__h1"])


class CoverageDenominatorTests(unittest.TestCase):
    def test_common_history_starts_on_decision_after_latest_ready_source_date(self):
        dates = np.arange("2020-01-01", "2020-05-01", dtype="datetime64[D]")
        series = {}
        for iid in TARGET_IDS + MACRO_IDS:
            n = len(dates)
            changes = np.r_[np.nan, np.ones(n - 1, dtype=float)]
            series[iid] = InstrumentSeries(
                iid, dates, np.asarray([f"t{i}" for i in range(n)], dtype=object),
                np.linspace(10.0, 20.0, n), np.zeros(n, dtype=int), changes,
            )
        inputs = SimpleNamespace(series=series, decision_dates=dates)
        start, ready = _common_history_start(inputs)
        latest_ready = max(value for value in ready.values() if value is not None)
        self.assertGreater(start, latest_ready)
        self.assertEqual(start, str(dates[61]))


if __name__ == "__main__":
    unittest.main()
