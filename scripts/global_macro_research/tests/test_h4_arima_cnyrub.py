from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h4_arima_cnyrub import (
    CANDIDATES, _random_expected_loss, annual_robustness, bootstrap_correlation,
    holm, paired_block_bootstrap, select_arima, summarize, walk_forward,
)


class H4ArimaCnyRubTests(unittest.TestCase):
    def test_candidate_family_is_bounded(self):
        self.assertEqual(CANDIDATES, ((0, 0), (1, 0), (0, 1), (1, 1)))

    def test_train_only_arima_selection_on_synthetic_ar1(self):
        rng = np.random.default_rng(42)
        e = rng.normal(0, 0.01, 1400)
        x = np.zeros(1400)
        for i in range(1, len(x)):
            x[i] = 0.35 * x[i - 1] + e[i]
        fitted, order, details = select_arima(x)
        self.assertIsNotNone(fitted)
        self.assertIn(order, CANDIDATES)
        self.assertEqual(len(details["candidates"]), 4)

    def test_block_bootstrap_is_deterministic_and_directional(self):
        delta = np.full(240, -0.5)
        a = paired_block_bootstrap(delta, repetitions=300, block=20, seed=7)
        b = paired_block_bootstrap(delta, repetitions=300, block=20, seed=7)
        self.assertEqual(a, b)
        self.assertLess(a["delta_mse"], 0)
        self.assertLess(a["p_one_sided"], 0.02)
        short = paired_block_bootstrap(np.arange(20.0), repetitions=100, block=20)
        self.assertTrue(np.isnan(short["p_one_sided"]))

    def test_correlation_bootstrap_detects_positive_relation(self):
        rng = np.random.default_rng(11)
        y = rng.normal(size=500)
        p = y + rng.normal(0, 0.2, size=500)
        result = bootstrap_correlation(y, p, repetitions=300, block=20, seed=8)
        self.assertGreater(result["predictive_ic"], 0.8)
        self.assertLess(result["p_two_sided"], 0.05)

    def test_random_loss_is_expected_squared_error(self):
        hist = np.array([-1.0, 1.0])
        result = _random_expected_loss(0.0, hist, np.random.default_rng(1), draws=10000)
        self.assertAlmostEqual(result, 1.0, delta=0.05)

    def test_holm_fixed_family(self):
        adjusted = holm([0.001, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.1])
        self.assertEqual(len(adjusted), 10)
        self.assertTrue(all(x >= p for x, p in zip(adjusted, [0.001,0.02,0.03,0.04,0.05,0.06,0.07,0.08,0.09,0.1])))

    def test_annual_robustness_flags_monotonic_deterioration(self):
        rows = []
        for i, (year, ratio) in enumerate(zip(range(2020, 2026), [0.7, 0.8, 0.9, 1.0, 1.1, 1.2])):
            rows.extend([
                {"horizon": 5, "year": year, "forecast": "arima", "mse": ratio, "predictive_ic": 0.2 - i * 0.03},
                {"horizon": 5, "year": year, "forecast": "zero", "mse": 1.0, "predictive_ic": np.nan},
                {"horizon": 5, "year": year, "forecast": "expanding_mean", "mse": 1.1, "predictive_ic": np.nan},
            ])
        result = annual_robustness(pd.DataFrame(rows))
        self.assertTrue(bool(result.loc[result.horizon.eq(5), "monotonic_degradation_flag"].iloc[0]))

    def test_monthly_walk_forward_rejects_insufficient_history_without_fake_forecasts(self):
        dates = pd.date_range("2020-01-01", periods=100, freq="B")
        panel = pd.DataFrame({
            "decision_date": dates, "source_close_date": dates - pd.Timedelta(days=1),
            "source_index": np.arange(100), "continuity_segment": np.zeros(100, dtype=int),
            "fold_month": dates.to_period("M"),
            "actual_h5": np.zeros(100), "actual_h20": np.zeros(100),
            "target_end_h5": dates + pd.Timedelta(days=5),
            "target_end_h20": dates + pd.Timedelta(days=20),
        })
        class Series:
            returns = np.zeros(101)
            segments = np.zeros(101, dtype=int)
            dates = np.arange(np.datetime64("2020-01-01"), np.datetime64("2020-01-01") + np.timedelta64(101, "D"))
        predictions, fits = walk_forward(panel, Series(), min_pretrain=1260)
        self.assertTrue(predictions.forecast_arima.isna().all())
        self.assertTrue(fits.status.eq("INSUFFICIENT_PRETRAIN").all())

    def test_summarize_uses_fixed_ten_comparison_family(self):
        n = 120
        dates = pd.date_range("2021-01-01", periods=n, freq="B")
        rng = np.random.default_rng(5)
        actual = rng.normal(0, 0.01, n)
        predictions = pd.DataFrame({
            "horizon": np.repeat([5, 20], n),
            "decision_date": list(dates) * 2,
            "actual": np.tile(actual, 2),
            "forecast_arima": np.tile(actual * 0.8, 2),
            "forecast_zero": np.zeros(2*n),
            "forecast_expanding_mean": np.zeros(2*n),
            "forecast_momentum20": np.zeros(2*n),
            "forecast_linreg_slope60": np.zeros(2*n),
            "random_expected_squared_error": np.tile(np.full(n, 0.0002), 2),
        })
        _, _, paired, _ = summarize(predictions, repetitions=100)
        self.assertEqual(len(paired), 10)
        self.assertEqual(paired.holm_p_family10.notna().sum(), 10)


if __name__ == "__main__":
    unittest.main()
