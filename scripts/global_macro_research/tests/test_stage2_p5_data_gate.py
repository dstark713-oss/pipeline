import sqlite3
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage2_p5_data_gate import build
from scripts.global_macro_research.stage2_p5_common import REQUIRED


def make_databases(root: Path, omit_instrument: str | None = None):
    processed = root / "processed.sqlite"
    panel = root / "panel.sqlite"
    dates = pd.date_range("2020-01-01", periods=181, freq="D")

    with sqlite3.connect(processed) as conn:
        conn.execute("CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT)")
        conn.executemany("INSERT INTO metadata VALUES (?,?)", [
            ("processing_version", "test-v1"),
            ("sample_upper_bound_inclusive", "2020-06-29"),
            ("source_inventory_fingerprint", "fingerprint-1"),
        ])
        conn.execute("CREATE TABLE instruments (instrument_id TEXT PRIMARY KEY)")
        conn.execute("""CREATE TABLE observations (
            instrument_id TEXT, observation_date TEXT, close REAL, status TEXT,
            continuity_segment INTEGER, source_candle_time TEXT
        )""")
        for iid in REQUIRED:
            if iid == omit_instrument:
                continue
            conn.execute("INSERT INTO instruments VALUES (?)", (iid,))
            rows = []
            price = 100.0
            rng = np.random.default_rng(sum(ord(ch) for ch in iid))
            returns = rng.normal(0.0002, 0.01, len(dates) - 1)
            closes = [price]
            for value in returns:
                closes.append(closes[-1] * np.exp(value))
            for day, close in zip(dates, closes):
                day_s = day.strftime("%Y-%m-%d")
                rows.append((iid, day_s, float(close), "USABLE", 0, day_s))
            conn.executemany("INSERT INTO observations VALUES (?,?,?,?,?,?)", rows)

    with sqlite3.connect(panel) as conn:
        conn.execute("CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT)")
        conn.executemany("INSERT INTO metadata VALUES (?,?)", [
            ("source_processing_version", "test-v1"),
            ("sample_upper_bound_inclusive", "2020-06-29"),
            ("source_inventory_fingerprint", "fingerprint-1"),
        ])
        conn.execute("CREATE TABLE decision_points (decision_date TEXT PRIMARY KEY)")
        conn.executemany(
            "INSERT INTO decision_points VALUES (?)",
            [(d.strftime("%Y-%m-%d"),) for d in dates[1:]],
        )
    return processed, panel


class P5DataGateTests(unittest.TestCase):
    def test_gate_passes_structure_and_preserves_pair_insufficient_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            processed, panel = make_databases(Path(tmp))
            result = build(processed, panel)
            self.assertEqual(result["gate_status"], "PASS")
            self.assertEqual(len(result["pair_results"]), 7)
            self.assertTrue(all(
                row["pair_readiness"] == "INSUFFICIENT"
                for row in result["pair_results"].values()
            ))

    def test_missing_required_instrument_blocks_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            processed, panel = make_databases(Path(tmp), omit_instrument="COPPER_FUT_YAHOO")
            result = build(processed, panel)
            self.assertEqual(result["gate_status"], "BLOCKED")
            self.assertIn("COPPER_FUT_YAHOO", result["missing_instruments"])


if __name__ == "__main__":
    unittest.main()
