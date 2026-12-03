import unittest

import numpy as np
import pandas as pd

from scripts.experiments.rs_rv_sizing.portfolio import calculate_metrics, simulate_portfolio, target_weights
from scripts.experiments.rs_rv_sizing.signals import build_rebalance_signals


class SizingTests(unittest.TestCase):
    def _signal(self):
        return pd.DataFrame({
            "secid": [f"S{i:02d}" for i in range(10)],
            "rs_rank": range(1, 11),
            "rv_quintile": [1, 1, 2, 2, 3, 3, 4, 4, 5, 5],
        })

    def test_fixed_weights_and_cash_are_not_renormalized(self):
        weights = target_weights(self._signal(), "rv")
        self.assertAlmostEqual(weights.sum(), 0.50)
        self.assertEqual(weights.tolist(), [0.10, 0.10, 0.075, 0.075, 0.05, 0.05, 0.025, 0.025, 0.0, 0.0])

    def test_missing_rv_retains_baseline_weight(self):
        signal = self._signal()
        signal.loc[0, "rv_quintile"] = np.nan
        weights = target_weights(signal, "rv")
        self.assertAlmostEqual(weights.iloc[0], 0.10)

    def test_random_assignment_preserves_exact_weight_multiset(self):
        signal = self._signal()
        expected = np.sort(target_weights(signal, "rv").to_numpy())
        actual = np.sort(target_weights(signal, "random", np.random.default_rng(42)).to_numpy())
        np.testing.assert_allclose(actual, expected)

    def test_rs_top10_uses_formation_return_and_full_cohort_rv(self):
        dates = pd.date_range("2020-01-01", periods=245, freq="B")
        names = [f"S{i:02d}" for i in range(12)]
        returns = pd.DataFrame(0.001, index=dates, columns=names)
        for rank, name in enumerate(names):
            returns[name] = (rank + 1) * 0.0001
        membership = pd.DataFrame({"tradedate": [dates[-1]] * 12, "secid": names})
        result = build_rebalance_signals(membership, returns, dates)
        self.assertEqual(len(result), 10)
        self.assertEqual(result.sort_values("rs_rank").iloc[0]["secid"], "S11")
        self.assertTrue(result["rv_quintile"].between(1, 5).all())

    def test_portfolio_uses_fixed_quantities_and_cash_between_rebalances(self):
        dates = pd.date_range("2020-01-01", periods=4, freq="B")
        names = [f"S{i:02d}" for i in range(10)]
        returns = pd.DataFrame(0.0, index=dates, columns=names)
        returns.iloc[0] = np.nan
        returns.loc[dates[1], "S00"] = 1.0
        stale = pd.DataFrame(False, index=dates, columns=names)
        terminal = stale.copy()
        signal = self._signal()
        signal.insert(0, "date", dates[0])
        daily, _ = simulate_portfolio(returns, stale, terminal, signal, [dates[0]], "rv")
        self.assertAlmostEqual(daily.loc[0, "portfolio_return"], 0.10)
        self.assertAlmostEqual(daily.loc[0, "cash_weight"], 0.50)

    def test_metrics_reflect_cash_and_drawdown(self):
        daily = pd.DataFrame({
            "portfolio_return": [0.10, -0.20, 0.10],
            "valid": [True, True, True],
            "invested_weight": [0.5, 0.5, 0.5],
            "cash_weight": [0.5, 0.5, 0.5],
            "stale_weight": [0.0, 0.0, 0.0],
            "terminal_weight": [0.0, 0.0, 0.0],
        })
        metrics = calculate_metrics(daily)
        self.assertLess(metrics["max_drawdown"], 0)
        self.assertAlmostEqual(metrics["mean_cash_weight"], 0.5)


if __name__ == "__main__":
    unittest.main()
