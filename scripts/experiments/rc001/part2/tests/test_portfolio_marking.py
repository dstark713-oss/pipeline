import unittest

import numpy as np
import pandas as pd

from scripts.experiments.rc001.part2.data import mark_prices_and_returns
from scripts.experiments.rc001.part2.portfolio import simulate_one_path


class PriceMarkingTests(unittest.TestCase):
    def test_pause_carries_last_close_and_recognizes_resumption_move(self):
        dates = pd.date_range("2020-01-01", periods=4, freq="B")
        prices = pd.DataFrame(
            {"PAUSE": [100.0, np.nan, np.nan, 110.0]},
            index=dates,
        )

        marked, returns, stale, delisted = mark_prices_and_returns(
            prices, delisting_grace_sessions=2
        )

        self.assertEqual(marked.loc[dates[1], "PAUSE"], 100.0)
        self.assertEqual(marked.loc[dates[2], "PAUSE"], 100.0)
        self.assertAlmostEqual(returns.loc[dates[1], "PAUSE"], 0.0)
        self.assertAlmostEqual(returns.loc[dates[2], "PAUSE"], 0.0)
        self.assertAlmostEqual(returns.loc[dates[3], "PAUSE"], 0.10)
        self.assertTrue(stale.loc[dates[1], "PAUSE"])
        self.assertTrue(stale.loc[dates[2], "PAUSE"])
        self.assertFalse(delisted["PAUSE"].any())

    def test_terminal_disappearance_is_zero_recovery(self):
        dates = pd.date_range("2020-01-01", periods=4, freq="B")
        prices = pd.DataFrame(
            {"EXIT": [100.0, np.nan, np.nan, np.nan]},
            index=dates,
        )

        marked, returns, stale, delisted = mark_prices_and_returns(
            prices, delisting_grace_sessions=2
        )

        self.assertEqual(marked.loc[dates[2], "EXIT"], 0.0)
        self.assertAlmostEqual(returns.loc[dates[2], "EXIT"], -1.0)
        self.assertAlmostEqual(returns.loc[dates[3], "EXIT"], 0.0)
        self.assertTrue(delisted.loc[dates[2], "EXIT"])
        self.assertTrue(delisted.loc[dates[3], "EXIT"])
        self.assertFalse(stale.loc[dates[2], "EXIT"])


class PortfolioSimulationTests(unittest.TestCase):
    def _signal(self, date):
        return pd.DataFrame({
            "date": [date, date],
            "secid": ["A", "B"],
            "past_rv": [0.1, 0.2],
            "rv_percentile": [0.25, 0.75],
        })

    def test_fixed_quantities_allow_weights_to_drift_between_rebalances(self):
        dates = pd.date_range("2020-01-01", periods=3, freq="B")
        returns = pd.DataFrame(
            {"A": [np.nan, 1.0, 0.0], "B": [np.nan, 0.0, 1.0]},
            index=dates,
        )

        daily, _ = simulate_one_path(
            returns=returns,
            signal_table=self._signal(dates[0]),
            horizon=2,
        )

        self.assertAlmostEqual(daily.loc[0, "portfolio_return"], 0.5)
        self.assertAlmostEqual(daily.loc[1, "portfolio_return"], 1.0 / 3.0)

    def test_missing_rebalance_signal_keeps_previous_holdings(self):
        dates = pd.date_range("2020-01-01", periods=3, freq="B")
        returns = pd.DataFrame(
            {"A": [np.nan, 0.0, 0.10], "B": [np.nan, 0.0, 0.0]},
            index=dates,
        )

        daily, turnover = simulate_one_path(
            returns=returns,
            signal_table=self._signal(dates[0]),
            horizon=1,
        )

        self.assertEqual(len(daily), 2)
        self.assertAlmostEqual(daily.loc[0, "portfolio_return"], 0.0)
        self.assertAlmostEqual(daily.loc[1, "portfolio_return"], 0.05)
        self.assertEqual(turnover["rebalance_count"], 1)


if __name__ == "__main__":
    unittest.main()
