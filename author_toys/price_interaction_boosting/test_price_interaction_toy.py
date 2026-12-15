"""Tests for AUTHOR TOY only; not part of Global Macro Research tests."""

import unittest

import numpy as np
import pandas as pd

from author_toys.price_interaction_boosting.price_interaction_toy import (
    build_feature_panel,
    forward_log_return,
    interaction_split_diagnostics,
    lagged_one_step_return,
    make_model,
    split_train_test,
)


class AuthorToyTests(unittest.TestCase):
    @staticmethod
    def series(n=80, step=0.01):
        dates = pd.date_range("2020-01-01", periods=n, freq="D")
        close = np.exp(np.arange(n, dtype=float) * step)
        return {
            "dates": dates,
            "close": close,
            "segments": np.zeros(n, dtype=int),
            "n": n,
        }

    def test_lagged_return_uses_only_predecision_close(self):
        item = self.series()
        decision = pd.Timestamp("2020-01-21")
        self.assertAlmostEqual(lagged_one_step_return(item, decision, 1), 0.01)
        self.assertAlmostEqual(lagged_one_step_return(item, decision, 2), 0.01)

    def test_forward_target_starts_after_decision_date(self):
        item = self.series()
        value, end = forward_log_return(item, pd.Timestamp("2020-01-10"), 1)
        self.assertEqual(end, pd.Timestamp("2020-01-11"))
        self.assertAlmostEqual(value, 0.01)

    def test_continuity_break_invalidates_lag_and_target(self):
        item = self.series()
        item["segments"][20:] = 1
        decision = pd.Timestamp("2020-01-22")
        self.assertTrue(np.isnan(lagged_one_step_return(item, decision, 1)))
        value, end = forward_log_return(item, pd.Timestamp("2020-01-20"), 2)
        self.assertTrue(np.isnan(value))
        self.assertTrue(pd.isna(end))

    def test_feature_panel_has_four_markets_and_fixed_lags(self):
        series = {
            "IMOEX": self.series(step=0.01),
            "BRENT_FUT_YAHOO": self.series(step=0.02),
            "CNYRUB_TOM": self.series(step=-0.001),
            "RGBI": self.series(step=0.003),
        }
        decisions = pd.date_range("2020-01-25", periods=20, freq="D").strftime("%Y-%m-%d").tolist()
        panel, meta = build_feature_panel(series, decisions)
        self.assertEqual(len(meta["feature_names"]), 24)
        self.assertEqual(set(panel.columns) - {"decision_date"}, set(meta["feature_names"]))
        self.assertGreater(len(panel), 0)

    def test_split_purges_training_targets_at_test_boundary(self):
        n = 500
        dates = pd.date_range("2020-01-01", periods=n, freq="D")
        frame = pd.DataFrame({
            "decision_date": dates,
            "target_end": dates + pd.Timedelta(days=5),
            "target": np.sin(np.arange(n) / 10),
        })
        train, test, cutoff = split_train_test(frame)
        self.assertLess(train["target_end"].max(), cutoff)
        self.assertGreaterEqual(test["decision_date"].min(), cutoff)

    def test_depth_two_model_reports_split_paths(self):
        rng = np.random.default_rng(29)
        x = rng.normal(size=(500, 4))
        y = x[:, 0] * x[:, 1] + 0.1 * rng.normal(size=500)
        names = ["imoex_ret_lag1", "brent_ret_lag1", "cnyrub_ret_lag1", "rgbi_ret_lag1"]
        model = make_model(2)
        model.fit(x, y)
        result = interaction_split_diagnostics(model, names)
        self.assertGreater(result["two_split_paths_n"], 0)
        self.assertGreaterEqual(result["cross_instrument_two_split_paths_n"], 0)
        self.assertLessEqual(result["cross_instrument_path_share"], 1.0)


if __name__ == "__main__":
    unittest.main()
