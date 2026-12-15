from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage2_b1a_rates import (
    _forward_target, _holm, _ols_fit_predict, _trailing_sum,
    paired_block_bootstrap, walk_forward,
)


class Stage2B1ARatesTests(unittest.TestCase):
    def test_trailing_return_sum_requires_complete_window(self):
        returns = np.array([np.nan, 0.01, 0.02, -0.01, 0.03])
        self.assertAlmostEqual(_trailing_sum(returns, 4, 3), 0.04)
        self.assertTrue(np.isnan(_trailing_sum(returns, 2, 3)))

    def test_forward_target_is_strictly_after_decision_and_checks_continuity(self):
        series = {
            "dates": np.array(["2020-01-01", "2020-01-02", "2020-01-03", "2020-01-06"], dtype="datetime64[D]"),
            "returns": np.array([np.nan, 0.01, 0.02, 0.03]),
            "segments": np.array([0, 0, 0, 0]),
        }
        value, end = _forward_target(series, np.datetime64("2020-01-02"), 2)
        self.assertAlmostEqual(value, 0.05)
        self.assertEqual(end, "2020-01-06")
        series["segments"][-1] = 1
        value, end = _forward_target(series, np.datetime64("2020-01-02"), 2)
        self.assertTrue(np.isnan(value))
        self.assertIsNone(end)

    def test_ols_recovers_linear_relation(self):
        x = np.arange(20, dtype=float).reshape(-1, 1)
        y = 2.0 + 3.0 * x[:, 0]
        pred = _ols_fit_predict(x, y, np.array([[20.0], [21.0]]))
        np.testing.assert_allclose(pred, [62.0, 65.0], atol=1e-10)

    def test_holm_uses_fixed_family_size(self):
        adjusted = _holm([0.001, 0.02, 0.03], family_size=3)
        self.assertEqual(len(adjusted), 3)
        self.assertAlmostEqual(adjusted[0], 0.003)
        self.assertTrue(all(a >= p for a, p in zip(adjusted, [0.001, 0.02, 0.03])))

    def test_block_bootstrap_preserves_nan_gaps_and_detects_positive_gain(self):
        values = np.ones(240, dtype=float)
        values[::7] = np.nan
        a = paired_block_bootstrap(values, repetitions=300, block=20, seed=7)
        b = paired_block_bootstrap(values, repetitions=300, block=20, seed=7)
        self.assertEqual(a, b)
        self.assertGreater(a["mean_gain_mse"], 0)
        self.assertLess(a["p_one_sided"], 0.02)
        self.assertEqual(a["timeline_n"], 240)
        self.assertEqual(a["n"], int(np.isfinite(values).sum()))

    def test_walk_forward_uses_expanding_train_and_purges_overlapping_labels(self):
        dates = pd.bdate_range("2018-01-01", periods=900)
        panel = pd.DataFrame({
            "instrument_id": "NASDAQ100_INDEX",
            "decision_date": dates,
            "target_h5": np.sin(np.arange(900) / 10),
            "target_h20": np.sin(np.arange(900) / 10),
            "target_end_date_h5": dates + pd.offsets.BDay(5),
            "target_end_date_h20": dates + pd.offsets.BDay(20),
            "own_return_1": np.cos(np.arange(900) / 7),
            "own_return_5": np.cos(np.arange(900) / 9),
            "own_return_20": np.cos(np.arange(900) / 11),
            "us13w_change_bps": np.sin(np.arange(900) / 13),
            "us5y_change_bps": np.sin(np.arange(900) / 15),
            "us10y_change_bps": np.sin(np.arange(900) / 17),
            "source_close_date": dates - pd.offsets.BDay(1),
        })
        predictions, folds = walk_forward(panel, min_train=756)
        self.assertFalse(predictions.empty)
        self.assertTrue(folds.loc[folds.status.eq("FITTED"), "train_n"].ge(756).all())
        for row in folds.loc[folds.status.eq("FITTED")].itertuples():
            self.assertLess(pd.Timestamp(row.train_max_target_end), pd.Timestamp(row.first_test_date))
        self.assertEqual(set(predictions.horizon.unique()), {5, 20})


if __name__ == "__main__":
    unittest.main()
