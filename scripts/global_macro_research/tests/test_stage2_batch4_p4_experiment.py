import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage2_batch4_p4_experiment import (
    build_residuals, circular_block_bootstrap, walk_forward,
)


class P4ExperimentTests(unittest.TestCase):
    @staticmethod
    def common_rows(n=8):
        rows = []
        for i in range(n):
            brent = 0.01 * (i + 1)
            fx = -0.003 * i
            imoex = 0.2 + 1.7 * brent - 0.8 * fx + (0.001 if i % 2 else -0.001)
            rows.append({
                "start": pd.Timestamp("2020-01-01") + pd.Timedelta(days=i),
                "end": pd.Timestamp("2020-01-02") + pd.Timedelta(days=i),
                "imoex_return": imoex,
                "brent_return": brent,
                "cnyrub_return": fx,
            })
        return rows

    def test_expanding_residual_uses_only_strictly_prior_intervals(self):
        rows = self.common_rows(10)
        out = build_residuals(rows, min_train=4)
        self.assertFalse(out[3]["residual_ready"])
        self.assertTrue(out[4]["residual_ready"])
        self.assertEqual(out[4]["residual_training_n"], 4)

        changed_future = [dict(r) for r in rows]
        for r in changed_future[5:]:
            r["imoex_return"] += 1000
            r["brent_return"] -= 500
        altered = build_residuals(changed_future, min_train=4)
        for i in range(5):
            if np.isfinite(out[i]["imoex_residual"]):
                self.assertAlmostEqual(out[i]["imoex_residual"], altered[i]["imoex_residual"])
            else:
                self.assertFalse(np.isfinite(altered[i]["imoex_residual"]))
        self.assertAlmostEqual(out[4]["imoex_residual"], altered[4]["imoex_residual"])

    def test_residual_not_available_before_756_prior_observations(self):
        out = build_residuals(self.common_rows(5), min_train=5)
        self.assertTrue(all(not row["residual_ready"] for row in out))
        self.assertTrue(all(np.isnan(row["imoex_residual"]) for row in out))

    def test_walk_forward_purges_full_target_end_and_matches_models(self):
        n = 930
        dates = pd.date_range("2020-01-01", periods=n, freq="D")
        rng = np.random.default_rng(7)
        frame = pd.DataFrame({
            "decision_date": dates,
            "target_h5": rng.normal(0, 0.01, n),
            "target_end_h5": dates + pd.Timedelta(days=5),
            "target_h20": rng.normal(0, 0.02, n),
            "target_end_h20": dates + pd.Timedelta(days=20),
            "rgbi_trailing_h1": rng.normal(size=n),
            "rgbi_trailing_h5": rng.normal(size=n),
            "rgbi_trailing_h20": rng.normal(size=n),
            "brent_return": rng.normal(size=n),
            "cnyrub_return": rng.normal(size=n),
            "imoex_residual": rng.normal(size=n),
        })
        predictions, folds = walk_forward(frame, dates.strftime("%Y-%m-%d").tolist(), min_train=756)
        self.assertFalse(predictions.empty)
        fitted = folds.loc[folds.status.eq("FITTED")]
        self.assertFalse(fitted.empty)
        for row in fitted.itertuples():
            self.assertLess(pd.Timestamp(row.train_max_target_end), pd.Timestamp(row.fold_month + "-01"))
        self.assertTrue(np.isfinite(predictions.baseline_prediction).all())
        self.assertTrue(np.isfinite(predictions.extended_prediction).all())
        self.assertEqual(predictions.groupby(["horizon", "decision_date"]).size().max(), 1)

    def test_bootstrap_is_reproducible_and_detects_positive_gain(self):
        x = np.r_[np.full(200, 0.5), np.full(100, np.nan)]
        a = circular_block_bootstrap(x, repetitions=500, block_days=40, seed=29)
        b = circular_block_bootstrap(x, repetitions=500, block_days=40, seed=29)
        self.assertEqual(a, b)
        self.assertEqual(a["n"], 200)
        self.assertGreater(a["mean_gain_mse"], 0)
        self.assertLess(a["p_one_sided"], 0.05)


if __name__ == "__main__":
    unittest.main()
