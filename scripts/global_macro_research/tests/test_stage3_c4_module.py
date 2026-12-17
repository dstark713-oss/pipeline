from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage3_c4_common import HORIZONS
from scripts.global_macro_research.stage3_c4_module import (
    MODEL_IDS,
    apply_mc_precision_gate,
    assemble_c4_module,
    run_c4_fold_workers,
)
from scripts.global_macro_research.stage3_c4_baselines import DEFAULT_PATHS, DEFAULT_BATCHES
from scripts.global_macro_research.stage3_c4_qr_pot import FEATURE_COLUMNS
from scripts.global_macro_research.volatility.data import ASSET_IDS, InstrumentSeries


def _series_map():
    dates = np.arange(
        np.datetime64("2020-01-01"),
        np.datetime64("2021-01-01"),
        dtype="datetime64[D]",
    )
    output = {}
    for j, iid in enumerate(ASSET_IDS):
        returns = np.full(len(dates), np.nan, dtype=float)
        returns[1:] = 0.0001 * (j + 1)
        closes = np.full(len(dates), 100.0 + j)
        for k in range(1, len(dates)):
            closes[k] = closes[k - 1] * np.exp(returns[k])
        output[iid] = InstrumentSeries(
            iid,
            dates,
            closes,
            np.zeros(len(dates), dtype=int),
            returns,
            np.full(len(dates), "USABLE", dtype=object),
        )
    return output


def _fold_panel():
    fold_start = pd.Timestamp("2020-12-01")
    decision_date = pd.Timestamp("2020-12-02")
    rows = []
    for iid in ASSET_IDS:
        row = {
            "decision_date": decision_date,
            "source_close_date": pd.Timestamp("2020-12-01"),
            "instrument_id": iid,
            "ewma_daily_variance_h5": 0.0001,
            "ewma_scale_h5": 0.02,
            "ewma_scale_h20": 0.04,
            "target_status_h5": "OK",
            "target_end_close_date_h5": pd.Timestamp("2020-11-01"),
            "standardized_loss_h5": 1.0,
            "target_status_h20": "OK",
            "target_end_close_date_h20": pd.Timestamp("2020-11-01"),
            "standardized_loss_h20": 1.0,
        }
        row.update({name: 0.1 for name in FEATURE_COLUMNS})
        rows.append(row)
    return pd.DataFrame(rows), fold_start, decision_date


class Stage3C4ModuleArchitectureTests(unittest.TestCase):
    def test_ten_instrument_tasks_are_capped_at_five_processes(self):
        panel, fold_start, _ = _fold_panel()
        series = _series_map()
        shared = {
            "fold_start": fold_start,
            "initial_variance": 0.0001,
            "gaussian_garch": {"status": "SYNTHETIC_GARCH_UNAVAILABLE"},
            "student_t_garch": {"status": "SYNTHETIC_STUDENT_T_UNAVAILABLE"},
        }
        rows, metadata = run_c4_fold_workers(
            panel,
            series,
            fold_start,
            shared,
            max_workers=5,
            n_paths=2_000,
            n_batches=2,
        )
        self.assertEqual(metadata["instrument_tasks_submitted"], 10)
        self.assertEqual(metadata["instrument_tasks_completed"], 10)
        self.assertLessEqual(metadata["observed_max_concurrency"], 5)
        self.assertLessEqual(len(metadata["worker_pids"]), 5)
        self.assertEqual(metadata["inner_thread_limit"], 1)
        self.assertEqual(len(rows), 10 * len(HORIZONS) * len(MODEL_IDS))

    def test_assembler_keeps_one_fixed_ten_instrument_module(self):
        panel, _, decision_date = _fold_panel()
        rows = []
        for iid in ASSET_IDS[:2]:
            for horizon in HORIZONS:
                for model in MODEL_IDS:
                    rows.append({
                        "decision_date": decision_date,
                        "instrument_id": iid,
                        "horizon": horizon,
                        "model": model,
                        "status": "OK",
                        "var_lower": -0.02,
                        "es_lower": -0.03,
                    })
        module = assemble_c4_module(decision_date, rows)
        self.assertEqual(len(module["instruments"]), 10)
        self.assertEqual(module["status"], "PARTIAL")
        self.assertEqual(module["selector_contract"]["status"], "NOT_PROMOTED")
        self.assertEqual(module["instruments"][ASSET_IDS[0]]["status"], "OK")
        self.assertEqual(module["instruments"][ASSET_IDS[2]]["status"], "NO_RESULT")

    def test_assembler_normalizes_nonfinite_values_for_json(self):
        decision_date = pd.Timestamp("2020-12-02")
        row = {
            "decision_date": decision_date,
            "instrument_id": ASSET_IDS[0],
            "horizon": 5,
            "model": MODEL_IDS[0],
            "status": "FAILED",
            "var_lower": np.nan,
        }
        module = assemble_c4_module(decision_date, [row])
        value = module["instruments"][ASSET_IDS[0]]["horizons"]["5"][MODEL_IDS[0]]["var_lower"]
        self.assertIsNone(value)

    def test_module_snapshot_normalizes_missing_source_close_timestamp(self):
        decision_date = pd.Timestamp("2020-12-02")
        row = {
            "decision_date": decision_date,
            "source_close_date": pd.NaT,
            "instrument_id": ASSET_IDS[0],
            "horizon": 5,
            "model": MODEL_IDS[0],
            "status": "NO_SOURCE_CLOSE",
            "var_lower": np.nan,
            "es_lower": np.nan,
        }
        module = assemble_c4_module(decision_date, [row])
        forecast = module["instruments"][ASSET_IDS[0]]["horizons"]["5"][MODEL_IDS[0]]
        self.assertIsNone(forecast["source_close_date"])
        self.assertIsNone(forecast["var_lower"])

    def test_assembler_rejects_duplicate_result_keys(self):
        decision_date = pd.Timestamp("2020-12-02")
        row = {
            "decision_date": decision_date,
            "instrument_id": ASSET_IDS[0],
            "horizon": 5,
            "model": MODEL_IDS[0],
            "status": "OK",
        }
        with self.assertRaises(ValueError):
            assemble_c4_module(decision_date, [row, row])

    def test_frozen_monte_carlo_defaults_are_500k_by_20(self):
        self.assertEqual(DEFAULT_PATHS, 500_000)
        self.assertEqual(DEFAULT_BATCHES, 20)
        self.assertEqual(DEFAULT_PATHS // DEFAULT_BATCHES, 25_000)

    def test_mc_precision_gate_passes_only_with_fixed_paths_and_tolerances(self):
        forecast = {
            "status": "OK",
            "mc_paths": 500_000,
            "mc_batches": 20,
            "mc_se_var": 0.0001,
            "mc_se_es": 0.0002,
        }
        passed = apply_mc_precision_gate(
            forecast, 0.02, n_paths=500_000, n_batches=20
        )
        self.assertEqual(passed["status"], "OK")
        self.assertTrue(passed["mc_precision_pass"])

        wrong_paths = apply_mc_precision_gate(
            {**forecast, "mc_paths": 1_000_000},
            0.02, n_paths=500_000, n_batches=20,
        )
        self.assertEqual(wrong_paths["status"], "INSUFFICIENT_MC_PRECISION")

        high_error = apply_mc_precision_gate(
            {**forecast, "mc_se_es": 0.0005},
            0.02, n_paths=500_000, n_batches=20,
        )
        self.assertEqual(high_error["status"], "INSUFFICIENT_MC_PRECISION")

        missing_diagnostics = apply_mc_precision_gate(
            {"status": "OK"},
            0.02, n_paths=500_000, n_batches=20,
        )
        self.assertEqual(missing_diagnostics["status"], "INSUFFICIENT_MC_PRECISION")

    def test_mc_precision_gate_never_overwrites_upstream_fit_failure(self):
        result = apply_mc_precision_gate(
            {"status": "GARCH_OPTIMIZATION_FAILED"},
            0.02, n_paths=500_000, n_batches=20,
        )
        self.assertEqual(result["status"], "GARCH_OPTIMIZATION_FAILED")

    def test_worker_count_above_five_is_rejected(self):
        with self.assertRaises(ValueError):
            run_c4_fold_workers(
                pd.DataFrame(),
                _series_map(),
                pd.Timestamp("2020-12-01"),
                {},
                max_workers=10,
            )


if __name__ == "__main__":
    unittest.main()
