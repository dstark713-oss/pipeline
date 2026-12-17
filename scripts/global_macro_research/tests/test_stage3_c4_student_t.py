from __future__ import annotations

import unittest

import numpy as np
import pandas as pd
from scipy.special import stdtrit
from scipy.stats import t as student_t

from scripts.global_macro_research.stage3_c4_baselines import _sobol_uniform_batches
from scripts.global_macro_research.stage3_c4_student_t import (
    _filter_variance_matrix,
    _standardized_student_t_logpdf,
    _standardized_student_t_shocks,
    STUDENT_T_PPF_MAX_ABS_ERROR,
    STUDENT_T_PPF_U_MIN,
    fit_student_t_garch_fold,
    student_t_garch_path_forecasts,
)
from scripts.global_macro_research.volatility.data import ASSET_IDS, InstrumentSeries
from scripts.global_macro_research.volatility.h3b import _garch_filter


class Stage3C4StudentTGarchTests(unittest.TestCase):
    def test_standardized_student_t_has_unit_variance(self):
        rng = np.random.default_rng(29)
        nu = 5.5
        draws = rng.standard_t(nu, size=300_000) * np.sqrt((nu - 2.0) / nu)
        self.assertAlmostEqual(float(np.var(draws)), 1.0, delta=0.015)

    def test_standardized_logpdf_matches_scaled_scipy_density(self):
        z = np.asarray([-2.0, -0.5, 0.0, 0.75, 2.5])
        nu = 7.0
        scale = np.sqrt((nu - 2.0) / nu)
        expected = student_t.logpdf(z / scale, df=nu) - np.log(scale)
        actual = _standardized_student_t_logpdf(z, nu)
        np.testing.assert_allclose(actual, expected, rtol=1e-12, atol=1e-12)

    def test_student_t_logpdf_rejects_nonfinite_or_invalid_nu(self):
        for nu in (2.0, 1.9, np.nan, np.inf):
            with self.assertRaises(ValueError):
                _standardized_student_t_logpdf(np.asarray([0.0]), nu)

    def test_student_t_variance_filter_matches_h3b_recursion(self):
        segments = [
            np.asarray([0.01, -0.02, 0.005, 0.003]),
            np.asarray([-0.01, 0.015, 0.002]),
        ]
        omega, alpha, beta, initial = 1e-6, 0.08, 0.88, 1e-4
        max_len = max(map(len, segments))
        innovations = np.zeros((len(segments), max_len), dtype=float)
        for i, values in enumerate(segments):
            innovations[i, 0] = initial
            innovations[i, 1:len(values)] = omega + alpha * np.square(values[:-1])
        actual = _filter_variance_matrix(innovations, beta)
        for i, values in enumerate(segments):
            expected = _garch_filter(values, omega, alpha, beta, initial)
            np.testing.assert_allclose(actual[i, :len(values)], expected, rtol=1e-13, atol=1e-15)

    def test_student_t_ppf_spline_matches_exact_scipy_and_uses_exact_tails(self):
        for nu in (2.05, 2.2, 3.0, 8.0, 40.0, 150.0, 200.0):
            uniforms = np.concatenate([
                np.asarray([np.finfo(float).eps, 1e-6, 1e-4, STUDENT_T_PPF_U_MIN,
                            0.01, 0.05, 0.5, 0.95, 0.99,
                            1.0 - STUDENT_T_PPF_U_MIN, 1.0 - 1e-4,
                            1.0 - 1e-6, 1.0 - np.finfo(float).eps]),
                np.linspace(STUDENT_T_PPF_U_MIN, 1.0 - STUDENT_T_PPF_U_MIN, 20_001),
            ])
            actual, diagnostics = _standardized_student_t_shocks(uniforms, nu)
            clipped = np.clip(uniforms, np.finfo(float).eps, 1.0 - np.finfo(float).eps)
            expected = stdtrit(nu, clipped) * np.sqrt((nu - 2.0) / nu)
            np.testing.assert_allclose(actual, expected, rtol=0.0, atol=STUDENT_T_PPF_MAX_ABS_ERROR)
            self.assertLessEqual(diagnostics["max_abs_error"], STUDENT_T_PPF_MAX_ABS_ERROR)
            expected_tail_count = int(np.count_nonzero((clipped < STUDENT_T_PPF_U_MIN) | (clipped > 1.0 - STUDENT_T_PPF_U_MIN)))
            self.assertEqual(diagnostics["exact_tail_fallback_count"], expected_tail_count)
    def test_student_t_path_quantile_matches_one_step_theory(self):
        nu = 5.0
        variance = 0.0004
        n_paths = 100_000
        result = student_t_garch_path_forecasts(
            np.asarray([0.001, -0.002, 0.0015]),
            {
                "status": "OK",
                "omega": variance,
                "alpha": 0.0,
                "beta": 0.0,
                "nu": nu,
                "initial_variance": variance,
            },
            horizons=(1,),
            n_paths=n_paths,
            n_batches=20,
            seed=29,
        )[1]
        scale = np.sqrt(variance)
        expected = scale * np.sqrt((nu - 2.0) / nu) * student_t.ppf(0.05, df=nu)
        self.assertEqual(result["status"], "OK")
        self.assertLess(abs(result["var_lower"] - expected), 0.0008)
        self.assertLess(result["es_lower"], result["var_lower"])
        self.assertEqual(result["mc_paths"], n_paths)

        batch_var, batch_es = [], []
        innovation_scale = np.sqrt((nu - 2.0) / nu)
        for uniforms in _sobol_uniform_batches(29, 1, n_paths // 20, 20):
            draws = stdtrit(nu, np.clip(uniforms, np.finfo(float).eps, 1.0 - np.finfo(float).eps)) * innovation_scale
            values = scale * draws[:, 0]
            q = float(np.quantile(values, 0.05, method="linear"))
            batch_var.append(q)
            batch_es.append(float(np.mean(values[values <= q])))
        expected_var_se = float(np.std(batch_var, ddof=1) / np.sqrt(20))
        expected_es_se = float(np.std(batch_es, ddof=1) / np.sqrt(20))
        self.assertAlmostEqual(result["mc_se_var"], expected_var_se, delta=1e-10)
        self.assertAlmostEqual(result["mc_se_es"], expected_es_se, delta=1e-10)

    def test_student_t_paths_are_reproducible_and_propagate_fit_failure(self):
        params = {
            "status": "OK", "omega": 1e-5, "alpha": 0.08, "beta": 0.88,
            "nu": 6.0, "initial_variance": 1e-4,
        }
        args = dict(horizons=(5, 20), n_paths=10_000, n_batches=10, seed=77)
        a = student_t_garch_path_forecasts(np.asarray([0.001, -0.002, 0.001]), params, **args)
        b = student_t_garch_path_forecasts(np.asarray([0.001, -0.002, 0.001]), params, **args)
        for horizon in (5, 20):
            self.assertEqual(a[horizon]["var_lower"], b[horizon]["var_lower"])
            self.assertEqual(a[horizon]["es_lower"], b[horizon]["es_lower"])
        failed = student_t_garch_path_forecasts(
            np.asarray([0.001, -0.002]),
            {"status": "STUDENT_T_GARCH_OPTIMIZATION_FAILED"},
            horizons=(5,), n_paths=10_000, n_batches=10,
        )
        self.assertEqual(failed[5]["status"], "STUDENT_T_GARCH_OPTIMIZATION_FAILED")
        self.assertTrue(np.isnan(failed[5]["var_lower"]))

    def test_fit_returns_explicit_insufficient_status(self):
        dates = np.arange(
            np.datetime64("2020-01-01"),
            np.datetime64("2020-01-01") + np.timedelta64(5, "D"),
        )
        series = {}
        for j, iid in enumerate(ASSET_IDS):
            returns = np.full(len(dates), np.nan, dtype=float)
            returns[1:] = (j + 1) * 1e-4
            series[iid] = InstrumentSeries(
                iid, dates, np.full(len(dates), 100.0 + j),
                np.zeros(len(dates), dtype=int), returns,
                np.full(len(dates), "USABLE", dtype=object),
            )
        result = fit_student_t_garch_fold(series, pd.Timestamp("2020-03-01"))
        self.assertEqual(result["status"], "INSUFFICIENT_TRAIN_RETURNS")
        self.assertEqual(result["n_returns"], 40)


if __name__ == "__main__":
    unittest.main()
