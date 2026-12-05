from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.experiments.stock_picking.portfolio_test import (
    _top_weights,
    build_vintage_events,
    mark_open_prices,
    portfolio_metrics,
    prepare_oos_signals,
    simulate_portfolio,
)


class RidgePortfolioTest(unittest.TestCase):
    def setUp(self):
        self.calendar = pd.date_range("2025-01-01", periods=30, freq="B")

    def test_top10_is_deterministic_with_secid_tie_break(self):
        frame = pd.DataFrame({
            "secid": ["SBER", "A", "B", "C"],
            "score": [0.9, 0.9, 0.8, 0.7],
        })
        weights = _top_weights(frame, "score", top_n=2)
        self.assertEqual(list(weights), ["A", "SBER"])
        self.assertAlmostEqual(sum(weights.values()), 1.0)

    def test_vintage_enters_next_open_and_exits_after_h_intervals(self):
        signals = {
            self.calendar[0]: {"A": 1.0},
            self.calendar[1]: {"B": 1.0},
        }
        entries, exits = build_vintage_events(self.calendar, signals, hold_sessions=2)
        self.assertEqual(entries[1][self.calendar[0]], {"A": 1.0})
        self.assertEqual(entries[2][self.calendar[1]], {"B": 1.0})
        self.assertEqual(exits[3], [self.calendar[0]])
        self.assertEqual(exits[4], [self.calendar[1]])

    def test_oos_signal_builder_uses_ridge_predictions_and_excludes_lockbox(self):
        dates = [self.calendar[position] for position in (0, 2, 4, 6, 8)]
        fold_ids = ["wf1", "wf2", "wf3", "wf4", "final_lockbox"]
        prediction_rows = []
        feature_rows = []
        panel_rows = []
        for date, fold_id in zip(dates, fold_ids):
            for i in range(12):
                secid = f"S{i:02d}"
                prediction_rows.append({
                    "formation_date": date, "secid": secid, "horizon": 20,
                    "target": "B", "fold_id": fold_id, "algorithm": "ridge",
                    "prediction": float(i), "target_value": float(100 - i),
                })
                feature_rows.append({
                    "formation_date": date, "secid": secid,
                    "reference_rs_240_60_rank": float(12 - i),
                })
            for i in range(50):
                panel_rows.append({"tradedate": date, "secid": f"S{i:02d}"})
        ridge, rs, broad, meta = prepare_oos_signals(
            pd.DataFrame(prediction_rows), pd.DataFrame(feature_rows),
            pd.DataFrame(panel_rows), self.calendar,
        )
        self.assertEqual(len(ridge), 4)
        self.assertEqual(meta["fold_ids"], ["wf1", "wf2", "wf3", "wf4"])
        self.assertEqual(len(ridge[dates[0]]), 10)
        self.assertEqual(list(ridge[dates[0]])[0], "S11")
        self.assertEqual(list(rs[dates[0]])[0], "S00")
        self.assertEqual(len(broad[dates[0]]), 50)
        self.assertFalse(meta["final_lockbox_included"])

    def test_missing_signal_dates_do_not_create_or_redistribute_vintages(self):
        opens = pd.DataFrame({"A": [10.0] * 25}, index=self.calendar[:25])
        signals = {self.calendar[0]: {"A": 1.0}}
        path = simulate_portfolio(
            opens, self.calendar[:25], signals, cost_bps_per_side=0.0, strategy="test"
        )
        self.assertAlmostEqual(float(path.loc[1, "gross_exposure"]), 0.05)
        self.assertAlmostEqual(float(path.loc[10, "gross_exposure"]), 0.05)
        self.assertAlmostEqual(float(path.loc[22, "gross_exposure"]), 0.0)

    def test_effective_names_is_normalized_by_invested_exposure(self):
        opens = pd.DataFrame(
            {"A": [10.0] * 25, "B": [20.0] * 25},
            index=self.calendar[:25],
        )
        signals = {self.calendar[0]: {"A": 0.5, "B": 0.5}}
        path = simulate_portfolio(
            opens, self.calendar[:25], signals, cost_bps_per_side=0.0, strategy="test"
        )
        # The first vintage invests only 5% of NAV. Its two equally weighted
        # holdings still have an effective count of two, not 800.
        self.assertAlmostEqual(float(path.loc[1, "gross_exposure"]), 0.05)
        self.assertAlmostEqual(float(path.loc[1, "effective_names"]), 2.0)

    def test_unexecutable_entry_slice_stays_in_cash(self):
        opens = pd.DataFrame(
            {
                "A": [10.0, np.nan] + [10.0] * 23,
                "B": [20.0] * 25,
            },
            index=self.calendar[:25],
        )
        signals = {self.calendar[0]: {"A": 0.5, "B": 0.5}}
        path = simulate_portfolio(
            opens, self.calendar[:25], signals, cost_bps_per_side=0.0, strategy="test"
        )
        self.assertAlmostEqual(float(path.loc[1, "gross_exposure"]), 0.025)
        self.assertAlmostEqual(float(path.loc[1, "cash_weight"]), 0.975)
        self.assertGreater(float(path.loc[1, "unfilled_entry_weight"]), 0.0)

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
        opens = pd.DataFrame({"A": [10.0] * 25}, index=self.calendar[:25])
        signals = {self.calendar[0]: {"A": 1.0}}
        path = simulate_portfolio(
            opens, self.calendar[:25], signals, cost_bps_per_side=10.0, strategy="test"
        )
        self.assertGreater(path["transaction_cost"].sum(), 0.0)
        self.assertGreaterEqual(float(path["cash_weight"].min()), -1e-10)
        self.assertLess(float(path["nav"].iloc[-1]), 1.0)
        self.assertGreater(path.loc[1, "transaction_cost"], 0.0)
        self.assertGreater(path.loc[21, "transaction_cost"], 0.0)

    def test_missing_open_locks_expired_holding_until_next_executable_open(self):
        opens = pd.DataFrame(
            {"A": [10.0] * 30}, index=self.calendar
        )
        opens.loc[self.calendar[21], "A"] = np.nan
        signals = {self.calendar[0]: {"A": 1.0}}
        path = simulate_portfolio(
            opens, self.calendar, signals, cost_bps_per_side=0.0, strategy="test"
        )
        self.assertGreater(path.loc[21, "locked_exit_positions"], 0)
        self.assertGreater(path.loc[21, "stale_exposure"], 0.0)
        self.assertEqual(path.loc[22, "locked_exit_positions"], 0)
        self.assertAlmostEqual(path.loc[22, "gross_exposure"], 0.0)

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
            "executed_trade_count": [0, 10, 0, 10],
            "transaction_cost": [0.0] * 4,
            "execution_blocked": [False] * 4,
            "signal_entries_due": [0, 1, 0, 0],
            "locked_exit_positions": [0] * 4,
            "unfilled_entry_weight": [0.0] * 4,
            "cash_constrained_entry_weight": [0.0] * 4,
            "opened_vintages": [0, 1, 0, 0],
            "closed_vintages": [0, 0, 0, 1],
            "n_positions": [0, 10, 10, 10],
            "effective_names": [0.0, 10.0, 10.0, 10.0],
            "max_single_name_weight": [0.0, 0.1, 0.1, 0.1],
            "terminal_positions_written_off": [0] * 4,
            "active_vintages": [0, 1, 1, 0],
        })
        result = portfolio_metrics(path)
        self.assertLess(result["max_drawdown"], 0.0)
        self.assertLess(result["worst_session"], 0.0)
        self.assertIn("daily_cvar_99", result)
        self.assertIn("worst_20_session_return", result)


if __name__ == "__main__":
    unittest.main()
