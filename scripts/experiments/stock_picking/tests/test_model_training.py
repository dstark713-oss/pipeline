# scripts/experiments/stock_picking/tests/test_model_training.py
from __future__ import annotations

import unittest

import numpy as np

from scripts.experiments.stock_picking.model_training import (
    FEATURE_FAMILIES, _daily_metric_record, _make_model, feature_specifications,
)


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
        y = np.array([0.0, 0.1, 0.2, 0.3, 0.4, 0.5])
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

    def test_model_factory(self):
        self.assertTrue(hasattr(_make_model("ridge", "regression"), "fit"))
        self.assertTrue(hasattr(_make_model("hist_gradient_boosting", "classification"), "fit"))


if __name__ == "__main__":
    unittest.main()
