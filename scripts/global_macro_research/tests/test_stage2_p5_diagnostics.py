from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage2_p5_diagnostics import diagnose, ols_slope


class P5DiagnosticsTests(unittest.TestCase):
    def _write_fixture(self, root: Path, wrong_beta: bool = False) -> None:
        pair_ids = [
            "NASDAQ100_SP500", "BTC_ETH", "BRENT_COPPER", "IMOEX_BRENT",
            "IMOEX_CNYRUB", "IMOEX_RGBI", "CNYRUB_RGBI",
        ]
        x = np.linspace(-0.8, 0.9, 40)
        y = 0.6 * x + 0.015 * np.sin(np.arange(40))
        beta = ols_slope(x, y)
        if wrong_beta:
            beta += 0.1

        summary = []
        for pair in pair_ids:
            survivor = pair == "NASDAQ100_SP500"
            summary.append({
                "pair_id": pair,
                "pair_verdict": "SURVIVED" if survivor else ("INSUFFICIENT" if pair == "IMOEX_BRENT" else "KILLED"),
                "observed_beta": beta if survivor else np.nan,
                "shift_p_raw": 0.0001 if survivor else (np.nan if pair == "IMOEX_BRENT" else 0.5),
                "shift_p_holm": 0.0007 if survivor else (1.0 if pair == "IMOEX_BRENT" else 1.0),
                "block_n": 40 if survivor else 0,
            })
        pd.DataFrame(summary).to_csv(root / "pair_summary.csv", index=False)

        blocks = pd.DataFrame({
            "pair_id": ["NASDAQ100_SP500"] * 40,
            "segment_id": [1] * 40,
            "block_no": list(range(40)),
            "target_end": pd.date_range("2010-01-01", periods=40, freq="80D").strftime("%Y-%m-%d"),
            "feature_fisher_z": x,
            "target_fisher_z": y,
            "feature_corr_60": np.tanh(x),
            "target_corr_h20": np.tanh(y),
        })
        blocks.to_csv(root / "pair_blocks.csv", index=False)

        null = pd.DataFrame({
            "pair_id": ["NASDAQ100_SP500"] * 9999,
            "replication": np.arange(1, 10000),
            "slope": np.full(9999, -0.1),
            "valid_block_n": np.full(9999, 39),
            "segment_offsets": ["1:80"] * 9999,
        })
        null.to_csv(root / "circular_shift_null.csv", index=False)

    def test_reproduces_survivor_calculation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_fixture(root)
            report, details = diagnose(root)
            self.assertTrue(all(details["checks"].values()), report)
            self.assertIn("P5 diagnostic audit", report)

    def test_detects_reported_slope_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_fixture(root, wrong_beta=True)
            _, details = diagnose(root)
            self.assertFalse(details["checks"]["observed_slope_reproduces_report"])


if __name__ == "__main__":
    unittest.main()
