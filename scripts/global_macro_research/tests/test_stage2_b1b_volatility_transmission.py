from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage2_b1b_volatility_transmission import (
    PAIRS, _future_rv, _holm, _ols_predict, _rv_window,
    paired_block_bootstrap, walk_forward,
)


class Stage2B1BVolatilityTransmissionTests(unittest.TestCase):
    def test_rv20_uses_exact_trailing_valid_returns(self):
        returns = np.r_[np.nan, np.full(20, 0.01), 0.02]
        series = {"returns": returns}
        self.assertAlmostEqual(_rv_window(series, 20), 20 * 0.0001)
        returns[12] = np.nan
        self.assertTrue(np.isnan(_rv_window(series, 20)))

    def test_future_rv_starts_after_decision_and_rejects_segment_break(self):
        series = {
            "dates": np.array(["2020-01-01", "2020-01-02", "2020-01-03", "2020-01-06"], dtype="datetime64[D]"),
            "returns": np.array([np.nan, 0.01, 0.02, 0.03]),
            "segments": np.array([0, 0, 0, 0]),
        }
        rv, start, end = _future_rv(series, np.datetime64("2020-01-03"), 2)
        self.assertAlmostEqual(rv, 0.02**2 + 0.03**2)
        self.assertEqual(start, "2020-01-03")
        self.assertEqual(end, "2020-01-06")
        series["segments"][-1] = 1
        rv, start, end = _future_rv(series, np.datetime64("2020-01-03"), 2)
        self.assertTrue(np.isnan(rv))
        self.assertIsNone(end)

    def test_ols_predicts_linear_target(self):
        x = np.arange(10, dtype=float).reshape(-1, 1)
        y = 1.0 - 2.0*x[:, 0]
        pred = _ols_predict(x, y, np.array([[10.0], [11.0]]))
        np.testing.assert_allclose(pred, [-19.0, -21.0], atol=1e-10)

    def test_holm_fixed_three_test_family(self):
        adjusted = _holm([0.001, 0.02, 0.03], family_size=3)
        self.assertAlmostEqual(adjusted[0], 0.003)
        self.assertTrue(all(a >= p for a, p in zip(adjusted, [0.001, 0.02, 0.03])))

    def test_bootstrap_is_deterministic_and_keeps_missing_timeline_positions(self):
        values = np.ones(240)
        values[::9] = np.nan
        first = paired_block_bootstrap(values, repetitions=300, block=20, seed=13)
        second = paired_block_bootstrap(values, repetitions=300, block=20, seed=13)
        self.assertEqual(first, second)
        self.assertEqual(first["timeline_n"], 240)
        self.assertEqual(first["n"], int(np.isfinite(values).sum()))
        self.assertGreater(first["mean_gain_mse"], 0)

    def test_walk_forward_runs_only_registered_pairs_and_purges_targets(self):
        dates = pd.bdate_range("2017-01-02", periods=1000)
        frames = []
        for source, recipient in PAIRS:
            for horizon in (1, 5, 20):
                frames.append(pd.DataFrame({
                    "source_id": source, "recipient_id": recipient, "horizon": horizon,
                    "decision_date": dates,
                    "target_end_date": dates + pd.offsets.BDay(horizon),
                    "target_h1": np.sin(np.arange(len(dates))/7),
                    "target_h5": np.sin(np.arange(len(dates))/7),
                    "target_h20": np.sin(np.arange(len(dates))/7),
                    "log_recipient_rv20": np.cos(np.arange(len(dates))/11),
                    "log_source_rv20": np.cos(np.arange(len(dates))/13),
                    "source_close_date": dates-pd.offsets.BDay(1),
                    "recipient_close_date": dates-pd.offsets.BDay(1),
                    "target_start_date_h1": dates,
                    "target_start_date_h5": dates,
                    "target_start_date_h20": dates,
                    "target_end_date_h1": dates+pd.offsets.BDay(1),
                    "target_end_date_h5": dates+pd.offsets.BDay(5),
                    "target_end_date_h20": dates+pd.offsets.BDay(20),
                }))
        panel = pd.concat(frames, ignore_index=True)
        predictions, folds = walk_forward(panel, min_train=756)
        self.assertFalse(predictions.empty)
        self.assertEqual(set(predictions.horizon.unique()), {1, 5, 20})
        fitted = folds.loc[folds.status.eq("FITTED")]
        for row in fitted.itertuples():
            self.assertLess(pd.Timestamp(row.train_max_target_end), pd.Timestamp(row.first_test_date))


if __name__ == "__main__":
    unittest.main()
