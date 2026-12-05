from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.experiments.stock_picking.portfolio_test import (
    _top_weights,
    build_vintage_targets,
    mark_open_prices,
    portfolio_metrics,
    simulate_portfolio,
)


class RidgePortfolioTest(unittest.TestCase):
    def setUp(self):
        self.calendar = pd.date_range("2025-01-01", periods=8, freq="B")

    def test_top10_is_deterministic_with_secid_tie_break(self):
        frame = pd.DataFrame({
            "secid": ["SBER", "A", "B", "C"],
            "score": [0.9, 0.9, 0.8, 0.7],
        })
        weights = _top_weights(frame, "score", top_n=2)
        self.assertEqual(list(weights), ["A", "SBER"])
        self.assertAlmostEqual(sum(weights.values()), 1.0)

    def test_vintages_age_and_expire_after_holding_window(self):
        signals = {
            self.calendar[0]: {"A": 1.0},
            self.calendar[1]: {"B": 1.0},
        }
        targets = build_vintage_targets(self.calendar[:5], signals, hold_sessions=2)
        self.assertEqual(targets[0], {})
        self.assertAlmostEqual(targets[1]["A"], 0.5)
        self.assertAlmostEqual(targets[2]["A"], 0.5)
        self.assertAlmostEqual(targets[2]["B"], 0.5)
        self.assertAlmostEqual(targets[3]["B"], 0.5)
        self.assertEqual(targets[4], {})

    def test_missing_signal_vintage_remains_cash_not_redistributed(self):
        signals = {self.calendar[0]: {"A": 1.0}}
        targets = build_vintage_targets(self.calendar[:4], signals, hold_sessions=4)
        self.assertAlmostEqual(sum(targets[1].values()), 0.25)
        self.assertAlmostEqual(sum(targets[2].values()), 0.25)

    def test_terminal_writeoff_uses_grace_sessions(self):
        opens = pd.DataFrame(
            {"A": [10.0, np.nan, np.nan, np.nan], "B": [20.0, 20.0, 20.0, 20.0]},
            index=self.calendar[:4],
        )
        marked, stale, terminal = mark_open_prices(opens, grace_sessions=2)
        self.assertEqual(marked.loc[self.calendar[1], "A"], 10.0)
        self.assertTrue(stale.loc[self.calendar[1], "A"])
        self.assertEqual(marked.loc[self.calendar[2], "A"], 0.0)
        self.assertTrue(terminal.loc[self.calendar[2], "A"])

    def test_costs_are_charged_on_buys_and_sells(self):
        opens = pd.DataFrame(
            {"A": [10.0] * 5, "B": [20.0] * 5},
            index=self.calendar[:5],
        )
        targets = [
            {}, {"A": 1.0}, {"A": 1.0}, {}, {},
        ]
        path = simulate_portfolio(
            opens, self.calendar[:5], targets, cost_bps_per_side=10.0, strategy="test"
        )
        self.assertGreater(path["transaction_cost"].sum(), 0.0)
        self.assertGreaterEqual(float(path["cash_weight"].min()), -1e-10)
        self.assertLess(float(path["nav"].iloc[-1]), 1.0)

    def test_missing_open_prevents_fabricated_rebalance(self):
        opens = pd.DataFrame(
            {
                "A": [10.0, 10.0, np.nan, 10.0, 10.0],
                "B": [20.0, 20.0, 20.0, 20.0, 20.0],
            },
            index=self.calendar[:5],
        )
        targets = [
            {}, {"A": 1.0}, {"B": 1.0}, {"B": 1.0}, {"B": 1.0},
        ]
        path = simulate_portfolio(
            opens, self.calendar[:5], targets, cost_bps_per_side=0.0, strategy="test"
        )
        self.assertTrue(bool(path.loc[2, "rebalance_frozen"]))
        self.assertGreater(float(path.loc[2, "stale_exposure"]), 0.0)
        self.assertGreater(float(path.loc[2, "gross_exposure"]), 0.99)

    def test_metrics_include_tail_and_drawdown_diagnostics(self):
        path = pd.DataFrame({
            "strategy": ["test"] * 4,
            "cost_bps_per_side": [0.0] * 4,
            "nav": [1.0, 1.1, 0.99, 1.02],
            "daily_return": [0.0, 0.1, -0.1, 1.02 / 0.99 - 1.0],
            "gross_exposure": [0.0, 1.0, 1.0, 1.0],
            "cash_weight": [1.0, 0.0, 0.0, 0.0],
            "stale_exposure": [0.0] * 4,
            "turnover_notional": [0.0, 1.0, 0.0, 0.0],
            "transaction_cost": [0.0] * 4,
            "rebalance_frozen": [False] * 4,
            "n_positions": [0, 10, 10, 10],
            "effective_names": [0.0, 10.0, 10.0, 10.0],
            "max_single_name_weight": [0.0, 0.1, 0.1, 0.1],
            "terminal_positions_written_off": [0] * 4,
        })
        result = portfolio_metrics(path)
        self.assertLess(result["max_drawdown"], 0.0)
        self.assertLess(result["worst_session"], 0.0)
        self.assertIn("daily_cvar_99", result)
        self.assertIn("worst_20_session_return", result)


if __name__ == "__main__":
    unittest.main()
