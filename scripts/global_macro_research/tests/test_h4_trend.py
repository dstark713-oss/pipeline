from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h4_common import (
    build_feature_target_panel,
    holm,
    metric_row,
    paired_loss_bootstrap,
    walk_forward,
)
from scripts.global_macro_research.h4_linreg_slope import feature_value as slope_feature
from scripts.global_macro_research.h4_momentum import feature_value as momentum_feature
from scripts.global_macro_research.volatility.data import InstrumentSeries


class H4TrendTests(unittest.TestCase):
    def make_series(self, n=120):
        dates = np.arange(
            np.datetime64("2020-01-01"),
            np.datetime64("2020-01-01") + np.timedelta64(n, "D"),
            dtype="datetime64[D]",
        )
        returns = np.full(n, np.nan)
        returns[1:] = 0.001
        closes = 100.0 * np.exp(np.cumsum(np.nan_to_num(returns)))
        segments = np.zeros(n, dtype=int)
        return InstrumentSeries(
            "CNYRUB_TOM", dates, closes, segments, returns,
            np.asarray(["USABLE"] * n, dtype=object),
        )

    def test_momentum_is_sum_of_exactly_twenty_prior_returns(self):
        returns = np.full(30, np.nan)
        returns[1:] = 0.001
        returns[10:30] = 0.002
        self.assertAlmostEqual(momentum_feature(returns, 29), 0.04)
        self.assertTrue(np.isnan(momentum_feature(returns, 19)))

    def test_linreg_slope_uses_sixty_prior_closes_and_log_price(self):
        series = self.make_series(80)
        value = slope_feature(series.closes, series.segments, 79)
        self.assertAlmostEqual(value, 0.001, places=8)
        self.assertTrue(np.isnan(slope_feature(series.closes, series.segments, 58)))

    def test_features_use_strictly_prior_close_and_future_targets(self):
        series = self.make_series(120)
        decision_dates = np.asarray(
            [np.datetime64("2020-03-02")],
            dtype="datetime64[D]",
        )
        panel = build_feature_target_panel(
            series, decision_dates, "momentum_20", momentum_feature, "returns"
        )
        row = panel.iloc[0]
        self.assertLess(row.source_close_date, row.decision_date)
        self.assertGreaterEqual(row.target_end_close_date_h20, row.decision_date)
        self.assertAlmostEqual(row.momentum_20, 0.02)

    def test_purge_and_monthly_walk_forward(self):
        dates = pd.date_range("2017-01-01", periods=900, freq="B")
        rng = np.random.default_rng(42)
        feature = rng.normal(0, 0.01, len(dates))
        target = 0.15 * feature + rng.normal(0, 0.01, len(dates))
        panel = pd.DataFrame({
            "decision_date": dates,
            "source_close_date": dates - pd.Timedelta(days=1),
            "momentum_20": feature,
            "future_return_h5": target,
            "future_return_h20": target * 2,
            "future_return_h60": target * 3,
            "target_end_close_date_h5": dates + pd.Timedelta(days=5),
            "target_end_close_date_h20": dates + pd.Timedelta(days=20),
            "target_end_close_date_h60": dates + pd.Timedelta(days=60),
        })
        predictions = walk_forward(panel, "momentum_20", min_train_rows=100)
        self.assertFalse(predictions.empty)
        self.assertTrue((predictions.train_n >= 100).all())
        self.assertTrue((predictions.target_end_date > predictions.decision_date).all())
        self.assertTrue((predictions.train_max_target_end_date < predictions.decision_date).all())

    def test_bootstrap_determinism_and_short_sample(self):
        values = np.linspace(-1, 1, 120)
        a = paired_loss_bootstrap(values, repetitions=200, block=20, seed=3)
        b = paired_loss_bootstrap(values, repetitions=200, block=20, seed=3)
        self.assertEqual(a, b)
        self.assertTrue(np.isfinite(a["ci95_low"]))
        short = paired_loss_bootstrap(np.arange(50.0), repetitions=100, block=40)
        self.assertTrue(np.isnan(short["p_value"]))

    def test_bootstrap_preserves_missing_timeline_positions(self):
        values = np.linspace(-0.2, 0.2, 160)
        values[35:45] = np.nan
        result = paired_loss_bootstrap(values, repetitions=200, block=20, seed=9)
        self.assertEqual(result["timeline_n"], 160)
        self.assertEqual(result["n"], 150)
        self.assertGreater(result["effective_n_median"], 0)

    def test_holm_and_metrics(self):
        self.assertEqual(
            holm([0.01, 0.04, 0.03, 0.02], family_size=4),
            [0.04, 0.06, 0.06, 0.06],
        )
        result = metric_row(np.array([1.0, -1.0]), np.array([0.5, -0.5]))
        self.assertAlmostEqual(result["mse"], 0.25)
        self.assertEqual(result["directional_accuracy"], 1.0)


if __name__ == "__main__":
    unittest.main()
