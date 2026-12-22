from __future__ import annotations

import tempfile
import unittest
import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.data import TARGET_IDS
from scripts.global_macro_research.h6.shared_state.eda_states_walk_forward import run_eda_states_walk_forward


class EDAStatesWalkForwardTests(unittest.TestCase):
    def test_synthetic_panels_emit_40_tests_and_preserve_grid(self):
        rng = np.random.default_rng(7)
        dates = pd.date_range("2024-01-01", periods=210, freq="D").astype(str)
        raw = {"decision_date": dates}
        targets = {"decision_date": dates}
        anchors = {}
        for j, iid in enumerate(TARGET_IDS):
            raw[f"{iid}__tail_scale_63"] = np.abs(rng.normal(.02 + j * .001, .005, len(dates)))
            raw[f"{iid}__abs_return_persistence_126"] = rng.normal(.1, .08, len(dates))
            raw[f"{iid}__source_anchor"] = [f"{iid}-{d}" for d in dates]
            anchors[iid] = np.asarray([f"{iid}-{d}" for d in dates], dtype=object)
            for horizon in (5, 20):
                key = f"{iid}__H{horizon}"
                targets[key] = rng.normal(0, .01, len(dates))
                targets[f"{key}__end_date"] = (
                    pd.to_datetime(dates) + pd.to_timedelta(horizon, unit="D")
                ).astype(str)
        with tempfile.TemporaryDirectory() as tmp:
            result = run_eda_states_walk_forward(
                raw_descriptors=pd.DataFrame(raw), targets=pd.DataFrame(targets),
                source_anchors=anchors, output_dir=__import__("pathlib").Path(tmp) / "out",
                report_path=__import__("pathlib").Path(tmp) / "report.md",
            )
            reference_files = list((__import__("pathlib").Path(tmp) / "out" / "ecdf_references").glob("fold_*.npz"))
            self.assertGreater(len(reference_files), 0)
            report_text = (__import__("pathlib").Path(tmp) / "report.md").read_text(encoding="utf-8")
            self.assertIn("Statistical inference: all 40 registered EDA tests", report_text)
            self.assertIn("Target-cell gate metrics: all 40 cells", report_text)
            self.assertIn("Source-state support failures", report_text)
            self.assertIn("Raw p-values below 0.05 (unadjusted)", report_text)
        self.assertEqual(len(result["inference_frame"]), 40)
        self.assertEqual(len(result["oos_frame"]["decision_date"].unique()), len(dates) - 31)
        self.assertEqual(result["inference_frame"]["test_id"].nunique(), 40)
        self.assertGreater(result["train_fit_count"], 0)
        self.assertNotIn("train_frame", result)


if __name__ == "__main__":
    unittest.main()
