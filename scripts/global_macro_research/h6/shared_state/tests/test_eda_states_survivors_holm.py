from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.eda_states_survivors_holm import (
    EXPECTED_SURVIVORS,
    build_survivor_holm_report,
    holm_adjust,
)


class EDAStatesSurvivorHolmTests(unittest.TestCase):
    def test_holm_adjustment_is_monotone_and_restores_input_order(self):
        p = np.asarray([0.04, 0.001, 0.02, 0.8])
        adjusted = holm_adjust(p)
        self.assertTrue(np.all(adjusted >= p))
        self.assertAlmostEqual(adjusted[1], 0.004)
        self.assertAlmostEqual(adjusted[2], 0.06)
        self.assertAlmostEqual(adjusted[0], 0.08)
        self.assertAlmostEqual(adjusted[3], 0.8)

    def test_eight_stability_survivors_report_uses_full_40_family(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ids = [
                "IMOEX", "RGBI", "CNYRUB_TOM", "SP500_INDEX", "NASDAQ100_INDEX",
                "BTCUSDT_SPOT", "ETHUSDT_SPOT", "BRENT_FUT_YAHOO",
                "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO",
            ]
            inference = []
            for iid in ids:
                for horizon in (5, 20):
                    for k in (2, 3):
                        inference.append({
                            "test_id": f"EDA|{iid}|H{horizon}|K{k}",
                            "instrument_id": iid, "horizon": horizon, "k": k,
                            "status": "TESTED", "p_value": 0.001 if iid == "GOLD_FUT_YAHOO" else 0.5,
                        })
            stability = []
            for k, iid, horizon in sorted(EXPECTED_SURVIVORS):
                stability.append({
                    "k": k, "target_instrument_id": iid, "target_horizon": horizon,
                    "target_cell_stability_pass": True,
                })
            pd.DataFrame(inference).to_csv(root / "target_cell_inference.csv", index=False)
            pd.DataFrame(stability).to_csv(root / "target_cell_stability.csv", index=False)
            (root / "run_metadata.json").write_text(
                '{"created_utc":"test","code_commit":"test","decision_rows":13484,"fold_count":443}',
                encoding="utf-8",
            )
            report = build_survivor_holm_report(root)
            self.assertIn("all 40 registered EDA-States joint hypotheses", report)
            self.assertIn("only the eight stability survivors are displayed", report)
            table_lines = [line for line in report.splitlines() if line.startswith("|")]
            self.assertEqual(len(table_lines), 10)  # header + separator + exactly eight survivor rows.
            self.assertTrue(table_lines[0].startswith("| Instrument |"))
            self.assertTrue(table_lines[1].startswith("|---"))
            self.assertEqual(len(table_lines[2:]), 8)
            self.assertIn("COPPER_FUT_YAHOO", report)
            self.assertIn("NASDAQ100_INDEX", report)
            self.assertIn("H20", report)

    def test_rejects_incomplete_family(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pd.DataFrame([{
                "test_id": "EDA|IMOEX|H5|K2", "instrument_id": "IMOEX",
                "horizon": 5, "k": 2, "status": "TESTED", "p_value": 0.01,
            }]).to_csv(root / "target_cell_inference.csv", index=False)
            pd.DataFrame(columns=[
                "k", "target_instrument_id", "target_horizon", "target_cell_stability_pass"
            ]).to_csv(root / "target_cell_stability.csv", index=False)
            (root / "run_metadata.json").write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "exactly 40"):
                build_survivor_holm_report(root)


if __name__ == "__main__":
    unittest.main()
