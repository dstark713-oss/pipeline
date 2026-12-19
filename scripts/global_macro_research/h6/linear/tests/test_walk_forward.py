from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.linear.walk_forward import run_linear_walk_forward


class WalkForwardTests(unittest.TestCase):
    def test_outer_fold_is_purged_and_anchor_fallback_is_recorded(self):
        dates = pd.date_range("2000-01-01", periods=253, freq="MS")
        rows = []
        for i, date in enumerate(dates):
            value = float(np.sin(i / 7.0) + i * 0.0001)
            rows.append({
                "instrument_id": "IMOEX",
                "decision_date": date,
                "source_close_date": date - pd.Timedelta(days=1),
                "feature_status": "OK",
                "f1": float(np.sin(i / 5.0)),
                "f2": float(np.cos(i / 9.0)),
                "future_return_h5": value,
                "future_return_h20": value * 1.5,
                "target_end_close_date_h5": date + pd.Timedelta(days=1),
                "target_end_close_date_h20": date + pd.Timedelta(days=2),
            })
        duplicate = rows[-1].copy()
        duplicate["decision_date"] = pd.Timestamp("2021-01-15")
        rows.append(duplicate)
        panel = pd.DataFrame(rows)
        registry = pd.DataFrame({
            "instrument_id": ["IMOEX", "IMOEX"],
            "feature_name": ["f1", "f2"],
        })
        predictions, folds, _ = run_linear_walk_forward(panel, registry)
        self.assertEqual(len(predictions), 4)
        self.assertTrue((predictions.decision_date == pd.Timestamp("2021-01-01")).all())
        self.assertTrue((predictions.train_max_target_end_date < predictions.decision_date).all())
        self.assertTrue((predictions.inner_tuning_status == "ANCHOR_NO_THREE_VALID_INNER_SPLITS").all())
        self.assertTrue((folds.loc[folds.fold_status.eq("OK"), "retained_feature_count"] == 2).all())


if __name__ == "__main__":
    unittest.main()
