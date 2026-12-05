from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

TOOL_DIR = Path(__file__).resolve().parents[1]
if str(TOOL_DIR) not in sys.path:
    sys.path.insert(0, str(TOOL_DIR))

from degradation import _historical_oos_monitor
from signals import _rank_candidates


class SignalToolTests(unittest.TestCase):
    def test_rank_candidates_descending_and_stable_tie_break(self):
        frame = pd.DataFrame({
            "secid": ["BBB", "AAA", "CCC", "DDD"],
            "score": [0.8, 0.8, 0.2, np.nan],
        })
        result = _rank_candidates(frame, "score", top_n=3)
        self.assertEqual([row["secid"] for row in result], ["AAA", "BBB", "CCC"])
        self.assertEqual([row["rank"] for row in result], [1, 2, 3])

    def test_missing_oos_artifact_is_unavailable_not_healthy(self):
        result = _historical_oos_monitor(
            Path("missing_daily_metrics.parquet"), pd.Timestamp("2026-12-01")
        )
        self.assertEqual(result["status"], "UNAVAILABLE")

    def test_historical_monitor_uses_paired_oos_dates(self):
        rows = []
        dates = pd.bdate_range("2020-01-01", periods=130)
        for date in dates:
            for algorithm, spec, lift in (
                ("ridge", "combined_all", 0.02),
                ("external_reference", "frozen_rs_240_60", 0.01),
            ):
                rows.append({
                    "fold_id": "wf1", "horizon": 20, "target": "B",
                    "algorithm": algorithm, "feature_spec": spec,
                    "formation_date": date, "top10_lift_over_cohort": lift,
                })
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metrics.parquet"
            pd.DataFrame(rows).to_parquet(path, index=False)
            result = _historical_oos_monitor(path, pd.Timestamp(dates[-1]))
        self.assertEqual(result["status"], "HEALTHY")
        self.assertAlmostEqual(
            result["windows"]["63"]["ridge_minus_rs_mean_lift"], 0.01, places=10
        )


if __name__ == "__main__":
    unittest.main()
