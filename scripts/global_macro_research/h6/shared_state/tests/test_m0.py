from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.availability import assess_freshness
from scripts.global_macro_research.h6.shared_state.coordinates import (
    BLOCKS, _window_change, fit_robust_scaler, transform_block_coordinates,
)
from scripts.global_macro_research.h6.shared_state.data import InstrumentSeries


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


if __name__ == "__main__":
    unittest.main()
