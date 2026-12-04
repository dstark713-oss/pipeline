# scripts/experiments/stock_picking/tests/test_model_training.py
from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.experiments.stock_picking.model_training import (
    FEATURE_FAMILIES, _daily_metric_record, _make_model, feature_specifications,
)
from scripts.experiments.stock_picking.model_review import build_incremental_comparisons


class ModelTrainingTests(unittest.TestCase):
    def test_feature_families_cover_exactly_ten_stage2_features(self):
        names = [name for columns in FEATURE_FAMILIES.values() for name in columns]
        self.assertEqual(len(names), 10)
        self.assertEqual(len(set(names)), 10)
        self.assertNotIn("reference_rs_240_60_rank", names)

    def test_family_specs_precede_combined_and_ablation(self):
        specs = feature_specifications()
        self.assertEqual([x["spec_type"] for x in specs[:4]], ["family_only"] * 4)
        self.assertEqual(specs[4]["feature_spec"], "combined_all")
        self.assertEqual(sum(x["spec_type"] == "family_ablation" for x in specs), 4)
        self.assertEqual(sum(x["spec_type"] == "two_family_interaction" for x in specs), 6)

    def test_daily_regression_metrics_reward_correct_ranking(self):
        y = np.arange(15, dtype="float64") / 10.0
        good = _daily_metric_record("2024-01-02", y, y, "regression")
        bad = _daily_metric_record("2024-01-02", y, -y, "regression")
        self.assertAlmostEqual(good["spearman"], 1.0)
        self.assertGreater(good["top10_mean_target"], bad["top10_mean_target"])

    def test_classification_metrics(self):
        y = np.array([0, 0, 0, 1, 1, 1])
        p = np.array([0.05, 0.1, 0.2, 0.7, 0.8, 0.9])
        row = _daily_metric_record("2024-01-02", y, p, "classification")
        self.assertAlmostEqual(row["average_precision"], 1.0)
        self.assertAlmostEqual(row["roc_auc"], 1.0)
        self.assertLess(row["log_loss"], 0.3)

    def test_paired_ablation_delta_sign(self):
        rows = []
        for date, full, ablated in [
            ("2024-01-02", 0.20, 0.10), ("2024-01-03", 0.15, 0.12),
        ]:
            base = {
                "fold_id": "wf1", "fold_type": "walk_forward", "block": "oos_50_60",
                "horizon": 5, "target": "A", "algorithm": "ridge",
                "formation_date": date, "n_test": 20,
            }
            rows.append({**base, "feature_spec": "combined_all",
                         "spearman": full, "top10_mean_target": 0.0,
                         "top10_lift_over_cohort": 0.0, "top10_precision": np.nan,
                         "average_precision": np.nan, "roc_auc": np.nan, "log_loss": np.nan})
            rows.append({**base, "feature_spec": "ablation_without__risk_control",
                         "spearman": ablated, "top10_mean_target": 0.0,
                         "top10_lift_over_cohort": 0.0, "top10_precision": np.nan,
                         "average_precision": np.nan, "roc_auc": np.nan, "log_loss": np.nan})
        result = build_incremental_comparisons(pd.DataFrame(rows))
        item = result[(result.comparison == "contribution_of__risk_control") &
                      (result.metric == "spearman")].iloc[0]
        self.assertAlmostEqual(item.mean_delta, 0.065)
        self.assertAlmostEqual(item.positive_share, 1.0)

    def test_combined_model_compared_with_frozen_rs(self):
        rows = []
        for date, model_score, rs_score in [
            ("2024-01-02", 0.30, 0.10), ("2024-01-03", 0.20, 0.15),
        ]:
            base = {
                "fold_id": "wf1", "fold_type": "walk_forward", "block": "oos_50_60",
                "horizon": 5, "target": "A", "formation_date": date, "n_test": 20,
                "top10_mean_target": 0.0, "top10_lift_over_cohort": 0.0,
                "top10_precision": np.nan, "average_precision": np.nan,
                "roc_auc": np.nan, "log_loss": np.nan,
            }
            rows.append({**base, "algorithm": "ridge", "feature_spec": "combined_all",
                         "spearman": model_score})
            rows.append({**base, "algorithm": "external_reference",
                         "feature_spec": "frozen_rs_240_60", "spearman": rs_score})
        result = build_incremental_comparisons(pd.DataFrame(rows))
        item = result[result.comparison_type == "combined_vs_frozen_rs"].iloc[0]
        self.assertAlmostEqual(item.mean_delta, 0.125)
        self.assertAlmostEqual(item.positive_share, 1.0)

    def test_model_factory(self):
        self.assertTrue(hasattr(_make_model("ridge", "regression"), "fit"))
        self.assertTrue(hasattr(_make_model("hist_gradient_boosting", "classification"), "fit"))


if __name__ == "__main__":
    unittest.main()
