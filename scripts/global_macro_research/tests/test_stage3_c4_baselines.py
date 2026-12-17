from __future__ import annotations

import unittest

import numpy as np
import pandas as pd
from scipy.special import ndtri
from scipy.stats import norm

from scripts.global_macro_research.stage3_c4_baselines import (
    _normal_var_es,
    _sobol_uniform_batches,
    ewma_gaussian_forecast,
    gaussian_garch_path_forecasts,
    forecast_origin_baselines,
)
from scripts.global_macro_research.volatility.h3b import _ewma_forecast
from scripts.global_macro_research.volatility.data import ASSET_IDS, InstrumentSeries


class Stage3C4BaselineAdapterTests(unittest.TestCase):
    def test_normal_var_es_sign_and_order(self):
        scale = 0.02
        var, es = _normal_var_es(scale)
        expected_var = scale * norm.ppf(0.05)
        expected_es = -scale * norm.pdf(norm.ppf(0.05)) / 0.05
        self.assertAlmostEqual(var, expected_var, places=14)
        self.assertAlmostEqual(es, expected_es, places=14)
        self.assertLess(es, var)
        self.assertLess(var, 0.0)

    def test_ewma_adapter_reuses_h3b_variance_forecast(self):
        returns = np.asarray([0.01, -0.02, 0.015, np.nan, 0.004, -0.003])
        initial_variance = 0.0002
        variance, status = _ewma_forecast(returns, initial_variance, 5)
        result = ewma_gaussian_forecast(returns, initial_variance, 5)
        self.assertEqual(status, "OK")
        self.assertEqual(result["status"], "OK")
        self.assertAlmostEqual(result["forecast_variance"], variance, places=14)
        self.assertAlmostEqual(result["forecast_scale"], np.sqrt(variance), places=14)
        self.assertLess(result["es_lower"], result["var_lower"])

    def test_ewma_adapter_preserves_failure_status(self):
        result = ewma_gaussian_forecast(np.asarray([np.nan, np.nan]), 0.0001, 5)
        self.assertEqual(result["status"], "NO_VALID_RETURN_HISTORY")
        self.assertTrue(np.isnan(result["var_lower"]))

    def test_gaussian_garch_paths_match_constant_variance_normal_limit(self):
        paths = 40_000
        result = gaussian_garch_path_forecasts(
            np.asarray([0.001, -0.002, 0.0015]),
            {
                "status": "OK",
                "omega": 0.0001,
                "alpha": 0.0,
                "beta": 0.0,
                "initial_variance": 0.0001,
            },
            horizons=(5, 20),
            n_paths=paths,
            n_batches=10,
            seed=123,
        )
        for horizon in (5, 20):
            self.assertEqual(result[horizon]["status"], "OK")
            scale = np.sqrt(horizon * 0.0001)
            expected_var = scale * norm.ppf(0.05)
            expected_es = -scale * norm.pdf(norm.ppf(0.05)) / 0.05
            self.assertLess(abs(result[horizon]["var_lower"] - expected_var), 0.0012)
            self.assertLess(abs(result[horizon]["es_lower"] - expected_es), 0.0018)
            self.assertEqual(result[horizon]["mc_paths"], paths)
            self.assertGreaterEqual(result[horizon]["mc_tail_paths"], 1_900)
            self.assertGreaterEqual(result[horizon]["mc_se_var"], 0.0)
            self.assertGreaterEqual(result[horizon]["mc_se_es"], 0.0)

        # Independently reproduce the 10 batch quantiles/ES values and their standard errors.
        batch_var_5, batch_es_5 = [], []
        for uniforms in _sobol_uniform_batches(123, 20, paths // 10, 10):
            shocks = ndtri(np.clip(uniforms, np.finfo(float).eps, 1.0 - np.finfo(float).eps))
            values = np.sqrt(0.0001) * np.cumsum(shocks, axis=1)[:, 4]
            q = float(np.quantile(values, 0.05, method="linear"))
            batch_var_5.append(q)
            batch_es_5.append(float(np.mean(values[values <= q])))
        expected_var_se = float(np.std(batch_var_5, ddof=1) / np.sqrt(10))
        expected_es_se = float(np.std(batch_es_5, ddof=1) / np.sqrt(10))
        self.assertAlmostEqual(result[5]["mc_se_var"], expected_var_se, places=14)
        self.assertAlmostEqual(result[5]["mc_se_es"], expected_es_se, places=14)

    def test_garch_path_kernel_matches_reference_recursion(self):
        from scripts.global_macro_research.stage3_c4_baselines import (
            GARCH_KERNEL_BACKEND, _garch_path_sums,
        )
        shocks = np.random.default_rng(20261218).normal(size=(257, 20))
        actual = _garch_path_sums(shocks, 0.0002, 1e-6, 0.08, 0.88, (5, 20))
        variance = np.full(shocks.shape[0], 0.0002)
        cumulative = np.zeros(shocks.shape[0])
        expected = np.empty((2, shocks.shape[0]))
        for step in range(1, 21):
            simulated = np.sqrt(variance) * shocks[:, step - 1]
            cumulative += simulated
            variance = 1e-6 + 0.08 * np.square(simulated) + 0.88 * variance
            if step == 5:
                expected[0] = cumulative
            elif step == 20:
                expected[1] = cumulative
        np.testing.assert_allclose(actual, expected, rtol=1e-13, atol=1e-15)
        self.assertIn(GARCH_KERNEL_BACKEND, {"NUMBA", "NUMPY"})

    def test_gaussian_garch_simulation_is_reproducible(self):
        returns = np.asarray([0.001, -0.002, 0.0015, 0.0005])
        params = {
            "status": "OK",
            "omega": 0.00001,
            "alpha": 0.08,
            "beta": 0.88,
            "initial_variance": 0.0001,
        }
        kwargs = dict(
            horizons=(5, 20), n_paths=10_000, n_batches=10, seed=77
        )
        first = gaussian_garch_path_forecasts(returns, params, **kwargs)
        second = gaussian_garch_path_forecasts(returns, params, **kwargs)
        for horizon in (5, 20):
            self.assertEqual(first[horizon]["var_lower"], second[horizon]["var_lower"])
            self.assertEqual(first[horizon]["es_lower"], second[horizon]["es_lower"])

    def test_failed_garch_fit_is_not_replaced_by_another_model(self):
        result = gaussian_garch_path_forecasts(
            np.asarray([0.01, -0.01]),
            {"status": "GARCH_OPTIMIZATION_FAILED"},
            horizons=(5, 20),
            n_paths=10_000,
            n_batches=10,
        )
        self.assertEqual(result[5]["status"], "GARCH_OPTIMIZATION_FAILED")
        self.assertTrue(np.isnan(result[5]["var_lower"]))

    def test_origin_adapter_emits_both_models_for_both_horizons(self):
        dates = np.arange(
            np.datetime64("2020-01-01"),
            np.datetime64("2020-01-01") + np.timedelta64(100, "D"),
        )
        series = {}
        for j, iid in enumerate(ASSET_IDS):
            returns = np.full(len(dates), np.nan, dtype=float)
            returns[1:] = (j + 1) * 0.0001
            closes = np.full(len(dates), 100.0 + j)
            for k in range(1, len(dates)):
                closes[k] = closes[k - 1] * np.exp(returns[k])
            series[iid] = InstrumentSeries(
                iid, dates, closes, np.zeros(len(dates), dtype=int),
                returns, np.full(len(dates), "USABLE", dtype=object),
            )
        rows = forecast_origin_baselines(
            series,
            ASSET_IDS[0],
            source_close_date=pd.Timestamp(dates[60]),
            decision_date=pd.Timestamp(dates[61]),
            fold_start=pd.Timestamp(dates[50]),
            garch_params={
                "status": "OK",
                "omega": 1e-8,
                "alpha": 0.05,
                "beta": 0.90,
                "initial_variance": 1e-8,
            },
            n_paths=2_000,
            n_batches=2,
        )
        self.assertEqual(len(rows), 4)
        self.assertEqual(
            {(row["model"], row["horizon"]) for row in rows},
            {
                ("EWMA_GAUSSIAN", 5),
                ("EWMA_GAUSSIAN", 20),
                ("GAUSSIAN_GARCH_1_1", 5),
                ("GAUSSIAN_GARCH_1_1", 20),
            },
        )
        self.assertTrue(all(row["status"] == "OK" for row in rows))

    def test_simulation_rejects_invalid_garch_stationarity(self):
        with self.assertRaises(ValueError):
            gaussian_garch_path_forecasts(
                np.asarray([0.01, -0.01]),
                {
                    "status": "OK",
                    "omega": 0.00001,
                    "alpha": 0.2,
                    "beta": 0.9,
                    "initial_variance": 0.0001,
                },
                horizons=(5,),
                n_paths=10_000,
                n_batches=10,
            )


if __name__ == "__main__":
    unittest.main()
