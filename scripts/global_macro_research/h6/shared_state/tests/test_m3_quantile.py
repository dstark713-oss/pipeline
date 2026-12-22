from __future__ import annotations

import unittest

import numpy as np

from scripts.global_macro_research.h6.shared_state.m3_quantile import fit_ridge_quantile


class M3QuantileTests(unittest.TestCase):
    def test_ridge_quantile_fit_is_deterministic_and_finite(self):
        rng = np.random.default_rng(20261223)
        x = rng.normal(size=(500, 3))
        y = 0.7 + 1.8 * x[:, 0] - 0.6 * x[:, 1] + rng.normal(scale=0.4, size=500)
        first = fit_ridge_quantile(x, y, quantile=0.50, alpha=1.0)
        second = fit_ridge_quantile(x, y, quantile=0.50, alpha=1.0)
        self.assertTrue(first.converged)
        self.assertTrue(np.isfinite(first.objective))
        self.assertAlmostEqual(first.intercept, second.intercept, places=10)
        self.assertTrue(np.allclose(first.coef, second.coef, atol=1e-10))
        self.assertEqual(first.alpha, 1.0)

    def test_intercept_is_not_penalized_and_l2_penalty_shrinks(self):
        x = np.linspace(-2.0, 2.0, 300).reshape(-1, 1)
        y = 4.0 + 3.0 * x[:, 0]
        weak = fit_ridge_quantile(x, y, quantile=0.50, alpha=0.01)
        strong = fit_ridge_quantile(x, y, quantile=0.50, alpha=1000.0)
        self.assertTrue(weak.converged)
        self.assertTrue(strong.converged)
        self.assertAlmostEqual(weak.intercept, 4.0, delta=0.05)
        self.assertLess(abs(strong.coef[0]), abs(weak.coef[0]))


if __name__ == "__main__":
    unittest.main()
