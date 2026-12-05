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

from degradation import _historical_oos_monitor, evaluate_degradation
from signals import _rank_candidates


class SignalToolTests(unittest.TestCase):
    def _metrics(self, dates, ridge_lift=0.02, rs_lift=0.01):
        rows = []
        for date in dates:
            for algorithm, spec, lift in (
                ("ridge", "combined_all", ridge_lift),
                ("external_reference", "frozen_rs_240_60", rs_lift),
            ):
                rows.append({
                    "fold_id": "wf1", "horizon": 20, "target": "B",
                    "algorithm": algorithm, "feature_spec": spec,
                    "formation_date": date, "top10_lift_over_cohort": lift,
                })
        return pd.DataFrame(rows)

    def _healthy_signals(self, as_of_date):
        return {
            "as_of_date": str(pd.Timestamp(as_of_date).date()),
            "shared": {"latest_cohort_size": 50},
            "rs": {"status": "HEALTHY", "diagnostics": {"candidate_count": 49}},
            "ridge": {
                "status": "HEALTHY",
                "diagnostics": {
                    "training_rows": 150121,
                    "candidate_count": 49,
                    "prediction_std": 0.01,
                },
            },
        }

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
        dates = pd.bdate_range("2020-01-01", periods=130)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metrics.parquet"
            self._metrics(dates).to_parquet(path, index=False)
            result = _historical_oos_monitor(path, pd.Timestamp(dates[-1]))
        self.assertEqual(result["status"], "HEALTHY")
        self.assertAlmostEqual(
            result["windows"]["63"]["ridge_minus_rs_mean_lift"], 0.01, places=10
        )

    def test_stale_oos_does_not_degrade_current_ridge_signal(self):
        dates = pd.bdate_range(end="2024-10-10", periods=130)
        as_of = pd.Timestamp("2026-12-05")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metrics.parquet"
            self._metrics(dates).to_parquet(path, index=False)
            monitor = evaluate_degradation(self._healthy_signals(as_of), path)

        self.assertEqual(monitor["ridge"]["historical_oos"]["status"], "STALE")
        self.assertEqual(monitor["ridge"]["status"], "HEALTHY")
        self.assertEqual(monitor["rs"]["status"], "HEALTHY")
        self.assertEqual(monitor["overall_status"], "HEALTHY")

    def test_recent_oos_underperformance_still_degrades_ridge(self):
        dates = pd.bdate_range(end="2026-12-04", periods=130)
        as_of = pd.Timestamp("2026-12-05")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metrics.parquet"
            self._metrics(dates, ridge_lift=0.005, rs_lift=0.01).to_parquet(path, index=False)
            monitor = evaluate_degradation(self._healthy_signals(as_of), path)

        self.assertEqual(monitor["ridge"]["historical_oos"]["status"], "DEGRADED")
        self.assertEqual(monitor["ridge"]["status"], "DEGRADED")
        self.assertEqual(monitor["overall_status"], "DEGRADED")


if __name__ == "__main__":
    unittest.main()
