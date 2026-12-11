from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.volatility.data import ASSET_IDS, InstrumentSeries
from scripts.global_macro_research.volatility.h3b import (
    _block_ci, _bootstrap_date_indices, _ewma_forecast, _garch_forecast,
    _garch_filter, _har_design, _holm, _qlike,
)
from scripts.global_macro_research.volatility.h3b_data import build_h3b_panel


class H3BTests(unittest.TestCase):
    def make_series(self, n: int = 100):
        dates = np.arange(
            np.datetime64("2020-01-01"),
            np.datetime64("2020-01-01") + np.timedelta64(n, "D"),
        )
        result = {}
        for j, iid in enumerate(ASSET_IDS):
            returns = np.full(n, np.nan)
            returns[1:] = 0.001 * (j + 1)
            closes = np.ones(n) * (100 + j)
            for k in range(1, n):
                closes[k] = closes[k - 1] * np.exp(returns[k])
            result[iid] = InstrumentSeries(
                iid, dates, closes, np.zeros(n, dtype=int), returns,
                np.full(n, "USABLE", dtype=object),
            )
        return result, dates

    def test_h3b_panel_uses_pit_rv_features_and_future_path(self):
        series, dates = self.make_series()
        panel = build_h3b_panel(series, dates)
        row = panel[
            panel.instrument_id.eq(ASSET_IDS[0])
            & panel.decision_date.eq(pd.Timestamp(dates[70]))
        ].iloc[0]
        self.assertEqual(row.feature_status, "OK")
        self.assertAlmostEqual(row.rv_past_1, 0.001 ** 2)
        self.assertAlmostEqual(row.rv_past_5, 5 * 0.001 ** 2)
        self.assertAlmostEqual(row.rv_past_20, 20 * 0.001 ** 2)
        self.assertAlmostEqual(row.rv_past_22, 22 * 0.001 ** 2)
        self.assertAlmostEqual(row.rv_future_5, 5 * 0.001 ** 2)
        self.assertEqual(row.target_status_h5, "OK")
        self.assertLess(row.source_close_date, row.target_end_close_date_h5)

    def test_h3b_panel_invalidates_future_target_at_continuity_break(self):
        series, dates = self.make_series()
        original = series[ASSET_IDS[0]]
        segments = original.segments.copy()
        segments[72:] = 1
        series[ASSET_IDS[0]] = InstrumentSeries(
            original.instrument_id, original.dates, original.closes,
            segments, original.returns, original.statuses,
        )
        panel = build_h3b_panel(series, dates)
        row = panel[
            panel.instrument_id.eq(ASSET_IDS[0])
            & panel.decision_date.eq(pd.Timestamp(dates[70]))
        ].iloc[0]
        self.assertEqual(row.target_status_h5, "CONTINUITY_BREAK")
        self.assertTrue(np.isnan(row.rv_future_5))

    def test_garch_forecast_is_cumulative_and_uses_shared_parameters(self):
        returns = np.asarray([0.01, -0.02, 0.015])
        params = {
            "omega": 0.00001, "alpha": 0.08, "beta": 0.88,
            "initial_variance": 0.0002,
        }
        h = _garch_filter(
            returns, params["omega"], params["alpha"], params["beta"],
            params["initial_variance"],
        )
        self.assertAlmostEqual(h[0], params["initial_variance"], places=12)
        next_h = params["omega"] + params["alpha"] * returns[-1] ** 2 + params["beta"] * h[-1]
        expected = []
        value = next_h
        for _ in range(5):
            expected.append(value)
            value = params["omega"] + (params["alpha"] + params["beta"]) * value
        forecast, status = _garch_forecast(returns, params, 5)
        self.assertEqual(status, "OK")
        self.assertAlmostEqual(forecast, sum(expected), places=12)

    def test_ewma_forecast_does_not_apply_last_return_twice(self):
        returns = np.asarray([0.01, 0.02])
        initial = 0.0001
        decay = 0.94
        h1 = decay * initial + (1 - decay) * returns[0] ** 2
        h2 = decay * h1 + (1 - decay) * returns[1] ** 2
        forecast, status = _ewma_forecast(returns, initial, 5, decay)
        self.assertEqual(status, "OK")
        self.assertAlmostEqual(forecast, 5 * h2, places=12)

    def test_qlike_is_scale_invariant_and_handles_zero_realized_variance(self):
        loss_a = _qlike(np.asarray([0.0, 0.01]), np.asarray([0.02, 0.02]))
        loss_b = _qlike(np.asarray([0.0, 0.01]) * 100.0, np.asarray([0.02, 0.02]) * 100.0)
        self.assertTrue(np.isfinite(loss_a).all())
        np.testing.assert_allclose(loss_a, loss_b, rtol=1e-12, atol=1e-12)

    def test_holm_keeps_predeclared_family_size_when_a_test_is_unavailable(self):
        adjusted = _holm([0.01, np.nan, 0.02, np.nan], family_size=4)
        self.assertAlmostEqual(adjusted[0], 0.04)
        self.assertTrue(np.isnan(adjusted[1]))
        self.assertAlmostEqual(adjusted[2], 0.06)
        self.assertTrue(np.isnan(adjusted[3]))

    def test_vectorized_block_bootstrap_preserves_contiguous_40_date_blocks(self):
        indices = _bootstrap_date_indices(120, repetitions=8, seed=7)
        self.assertEqual(indices.shape, (8, 120))
        for sample in indices:
            for start in (0, 40):
                block = sample[start:start + 40]
                expected = (block[0] + np.arange(40)) % 120
                np.testing.assert_array_equal(block, expected)

    def test_vectorized_block_ci_returns_finite_intervals(self):
        dates = pd.date_range("2020-01-01", periods=100, freq="D")
        frame = pd.DataFrame({
            "decision_date": dates,
            "actual_rv": np.linspace(0.01, 0.03, 100),
            "forecast_rv": np.linspace(0.012, 0.028, 100),
        })
        result = _block_ci(frame, repetitions=20, seed=11)
        for key in ("qlike", "mae", "rmse"):
            self.assertTrue(np.isfinite(result[key]).all())
            self.assertLessEqual(result[key][0], result[key][1])

    def test_har_design_has_three_shared_rv_scales_and_instrument_identity(self):
        frame = pd.DataFrame({
            "instrument_id": [ASSET_IDS[0], ASSET_IDS[1]],
            "rv_past_1": [0.01, 0.02],
            "rv_past_5": [0.05, 0.10],
            "rv_past_22": [0.22, 0.44],
        })
        design = _har_design(frame)
        self.assertEqual(design.shape, (2, 3 + len(ASSET_IDS) - 1))
        self.assertTrue(np.isfinite(design).all())


if __name__ == "__main__":
    unittest.main()
