from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage3_c4_experiment import (
    FIXED_BATCHES,
    FIXED_PATHS,
    FIXED_SEED,
    FIXED_WORKERS,
    _attach_realized_targets,
    _build_target_lookup,
    build_diagnostic_frames,
    _selector_safe_snapshot_rows,
    run_readiness_checks,
)
from scripts.global_macro_research.stage3_c4_common import ASSET_IDS


class Stage3C4ExperimentReadinessTests(unittest.TestCase):
    def test_readiness_checks_pass_without_loading_market_data(self):
        result = run_readiness_checks()
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(all(result["checks"].values()))
        self.assertEqual(result["simulation"]["method"], "RANDOMIZED_SCRAMBLED_SOBOL")
        self.assertEqual(result["simulation"]["paths_per_origin"], 40_960)
        self.assertEqual(result["simulation"]["batches"], 20)
        self.assertEqual(result["simulation"]["paths_per_batch"], 2_048)
        self.assertEqual(result["cpu"]["max_worker_processes"], 5)
        self.assertEqual(result["families"]["paired_comparisons"], 120)
        self.assertEqual(result["families"]["calibration_checks"], 60)

    def test_runner_constants_are_frozen(self):
        self.assertEqual(FIXED_PATHS, 40_960)
        self.assertEqual(FIXED_BATCHES, 20)
        self.assertEqual(FIXED_SEED, 29)
        self.assertEqual(FIXED_WORKERS, 5)

    def test_diagnostics_handle_no_successful_pot_or_garch_simulation(self):
        frame = pd.DataFrame([
            {
                "instrument_id": ASSET_IDS[0],
                "horizon": 5,
                "model": "POT_GPD",
                "status": "INSUFFICIENT_EXCEEDANCES",
            },
            {
                "instrument_id": ASSET_IDS[0],
                "horizon": 5,
                "model": "GAUSSIAN_GARCH_1_1",
                "status": "GARCH_OPTIMIZATION_FAILED",
            },
            {
                "instrument_id": ASSET_IDS[0],
                "horizon": 5,
                "model": "STUDENT_T_GARCH_1_1",
                "status": "STUDENT_T_OPTIMIZATION_FAILED",
            },
        ])
        pot, mc = build_diagnostic_frames(frame)
        self.assertEqual(len(pot), 1)
        self.assertEqual(len(mc), 2)
        self.assertTrue(mc["n_mc_attempted"].eq(0).all())
        self.assertTrue(mc["n_precision_fail"].eq(0).all())

    def test_selector_snapshot_strips_all_realized_forward_labels(self):
        rows = [{
            "decision_date": pd.Timestamp("2024-01-03"),
            "instrument_id": ASSET_IDS[0],
            "horizon": 5,
            "model": "EWMA_GAUSSIAN",
            "status": "OK",
            "var_lower": -0.02,
            "es_lower": -0.03,
            "target_return": -0.04,
            "target_status": "OK",
            "target_end_close_date": pd.Timestamp("2024-01-08"),
        }]
        safe = _selector_safe_snapshot_rows(rows)
        self.assertIn("var_lower", safe[0])
        self.assertFalse(any(key.startswith("target_") for key in safe[0]))

    def test_target_join_preserves_status_and_masks_unavailable_future_target(self):
        date = pd.Timestamp("2024-01-03")
        panel = pd.DataFrame([{
            "decision_date": date,
            "instrument_id": ASSET_IDS[0],
            "target_return_h5": -0.02,
            "target_status_h5": "OK",
            "target_end_close_date_h5": date + pd.Timedelta(days=5),
            "target_return_h20": np.nan,
            "target_status_h20": "NO_FUTURE_HORIZON",
            "target_end_close_date_h20": pd.NaT,
        }])
        rows = [
            {"decision_date": date, "instrument_id": ASSET_IDS[0], "horizon": 5, "model": "EWMA_GAUSSIAN"},
            {"decision_date": date, "instrument_id": ASSET_IDS[0], "horizon": 20, "model": "EWMA_GAUSSIAN"},
        ]
        lookup = _build_target_lookup(panel)
        enriched_cached = _attach_realized_targets(rows, panel, lookup)
        enriched = _attach_realized_targets(rows, panel)
        self.assertEqual(
            [row["target_status"] for row in enriched_cached],
            [row["target_status"] for row in enriched],
        )
        np.testing.assert_allclose(
            [row["target_return"] for row in enriched_cached],
            [row["target_return"] for row in enriched],
            equal_nan=True,
        )
        self.assertEqual(
            [row["target_end_close_date"] for row in enriched_cached],
            [row["target_end_close_date"] for row in enriched],
        )
        self.assertEqual(enriched[0]["target_return"], -0.02)
        self.assertEqual(enriched[0]["target_status"], "OK")
        self.assertTrue(np.isnan(enriched[1]["target_return"]))
        self.assertEqual(enriched[1]["target_status"], "NO_FUTURE_HORIZON")


if __name__ == "__main__":
    unittest.main()
