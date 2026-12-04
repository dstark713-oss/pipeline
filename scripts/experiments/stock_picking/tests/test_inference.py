# scripts/experiments/stock_picking/tests/test_inference.py
import unittest
import numpy as np
import pandas as pd
from scripts.experiments.stock_picking.inference import (
    block_bootstrap_sensitivity, hac_mean_inference, holm_adjust, run_inference,
)


class InferenceTests(unittest.TestCase):
    def test_holm_step_down(self):
        adjusted = holm_adjust([0.01, 0.04, 0.03, np.nan])
        self.assertAlmostEqual(adjusted[0], 0.03)
        self.assertAlmostEqual(adjusted[1], 0.06)
        self.assertAlmostEqual(adjusted[2], 0.06)
        self.assertTrue(np.isnan(adjusted[3]))

    def test_hac_positive_series(self):
        values = 0.02 + np.random.default_rng(1).normal(0, 0.001, 500)
        result = hac_mean_inference(values)
        self.assertAlmostEqual(result["mean_delta"], float(values.mean()))
        self.assertGreater(result["hac_ci95_low"], 0)
        self.assertEqual(result["hac_lag"], 299)

    def test_bootstrap_reproducible(self):
        folds = [np.arange(400, dtype=float) / 1000, np.arange(420, dtype=float) / 1000]
        self.assertEqual(
            block_bootstrap_sensitivity(folds, 120, reps=100, seed=7),
            block_bootstrap_sensitivity(folds, 120, reps=100, seed=7),
        )

    def test_full_families_and_lockbox_exclusion(self):
        rng = np.random.default_rng(42)
        rows = []
        for fi, fold in enumerate(("wf1", "wf2", "wf3", "wf4")):
            dates = pd.bdate_range("2018-01-01", periods=35) + pd.Timedelta(days=fi * 60)
            for target in ("A", "B", "C"):
                for horizon in (5, 20, 60):
                    for algorithm in ("ridge", "hist_gradient_boosting"):
                        for date in dates:
                            baseline = float(rng.normal(0, 0.01))
                            rows.append(dict(fold_id=fold, horizon=horizon, target=target,
                                algorithm=algorithm, feature_spec="combined_all",
                                formation_date=date, top10_lift_over_cohort=baseline + 0.02))
                            rows.append(dict(fold_id=fold, horizon=horizon, target=target,
                                algorithm="external_reference", feature_spec="frozen_rs_240_60",
                                formation_date=date, top10_lift_over_cohort=baseline))
                        for family in ("past_returns", "cross_security", "risk_control", "pit_liquidity"):
                            for date in dates:
                                rows.append(dict(fold_id=fold, horizon=horizon, target=target,
                                    algorithm=algorithm, feature_spec=f"ablation_without__{family}",
                                    formation_date=date, top10_lift_over_cohort=float(rng.normal(0, 0.01))))
        daily = pd.DataFrame(rows)
        lockbox = daily.iloc[:20].copy()
        lockbox["fold_id"] = "final_lockbox"
        summary, paired, boot = run_inference(pd.concat([daily, lockbox], ignore_index=True))
        self.assertEqual(summary.family.eq("combined_vs_rs").sum(), 18)
        self.assertEqual(summary.family.eq("family_ablation").sum(), 72)
        self.assertEqual(set(paired.fold_id.unique()), {"wf1", "wf2", "wf3", "wf4"})
        self.assertEqual(set(boot.block_length.unique()), {120, 240, 300})
        self.assertEqual(len(boot), 270)


if __name__ == "__main__":
    unittest.main()
