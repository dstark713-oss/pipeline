# scripts/experiments/stock_picking/tests/test_baseline_review.py
from __future__ import annotations

import unittest

import pandas as pd

from scripts.experiments.stock_picking.baseline_review import (
    build_baseline_review,
    render_baseline_review,
)


class BaselineReviewTests(unittest.TestCase):
    def test_fold_summary_and_random_reference(self):
        selector = pd.DataFrame([
            {"formation_date": "2020-01-02", "horizon": 5,
             "baseline": "frozen_rs_240_60_top10", "selected_count": 10,
             "valid_outcome_count": 10, "mean_target_relative_return": 0.01,
             "mean_forward_log_return": 0.02},
            {"formation_date": "2020-01-02", "horizon": 5,
             "baseline": "equal_weight_pit_top50", "selected_count": 50,
             "valid_outcome_count": 50, "mean_target_relative_return": 0.0,
             "mean_forward_log_return": 0.01},
        ])
        randoms = pd.DataFrame([
            {"formation_date": "2020-01-02", "horizon": 5, "draw": 0,
             "selected_count": 10, "valid_outcome_count": 10,
             "mean_target_relative_return": 0.002, "mean_forward_log_return": 0.012},
            {"formation_date": "2020-01-02", "horizon": 5, "draw": 1,
             "selected_count": 10, "valid_outcome_count": 8,
             "mean_target_relative_return": 0.004, "mean_forward_log_return": 0.014},
        ])
        manifest = pd.DataFrame([
            {"session_date": "2020-01-02", "block": "oos_50_60"},
        ])
        result = build_baseline_review(selector, randoms, manifest)
        rs = result[result.baseline == "frozen_rs_240_60_top10"].iloc[0]
        rnd = result[result.baseline == "matched_random_top10"].iloc[0]
        self.assertAlmostEqual(rs.mean_relative_return_bp, 100.0)
        self.assertAlmostEqual(rnd.mean_relative_return_bp, 30.0)
        self.assertAlmostEqual(rnd.rs_minus_random_relative_bp, 70.0)
        self.assertAlmostEqual(rnd.rs_minus_random_raw_bp, 70.0)
        self.assertAlmostEqual(rnd.outcome_coverage_pct, 90.0)
        report = render_baseline_review(result)
        self.assertIn("not confidence intervals", report)
        self.assertIn("final_lockbox", report)

    def test_missing_manifest_date_fails(self):
        selector = pd.DataFrame([{
            "formation_date": "2020-01-02", "horizon": 5,
            "baseline": "frozen_rs_240_60_top10", "selected_count": 10,
            "valid_outcome_count": 10, "mean_target_relative_return": 0.01,
            "mean_forward_log_return": 0.02,
        }])
        randoms = pd.DataFrame([{
            "formation_date": "2020-01-02", "horizon": 5, "draw": 0,
            "selected_count": 10, "valid_outcome_count": 10,
            "mean_target_relative_return": 0.002, "mean_forward_log_return": 0.012,
        }])
        manifest = pd.DataFrame(columns=["session_date", "block"])
        with self.assertRaises(ValueError):
            build_baseline_review(selector, randoms, manifest)


if __name__ == "__main__":
    unittest.main()
