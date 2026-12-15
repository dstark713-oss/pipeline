from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from scripts.global_macro_research.stage2_batch1_data_gate import DEFAULT_OUTPUT, build_report


class Stage2Batch1DataGateTests(unittest.TestCase):
    def _processed_db(self, path: Path) -> None:
        conn = sqlite3.connect(path)
        conn.executescript("""
            CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            INSERT INTO metadata VALUES ('processing_version', 'test-v1');
            INSERT INTO metadata VALUES ('sample_upper_bound_inclusive', '2026-12-01');
            INSERT INTO metadata VALUES ('source_inventory_fingerprint', 'abc');
        """)
        conn.commit()
        conn.close()

    def _panel_db(self, path: Path) -> None:
        conn = sqlite3.connect(path)
        conn.executescript("""
            CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE decision_points (decision_date TEXT, decision_timestamp_utc TEXT, convention TEXT);
            CREATE TABLE features (
                instrument_id TEXT, decision_date TEXT, feature_status TEXT, pit_eligibility TEXT,
                source_observation_date TEXT, feature_age_days INTEGER,
                feature_yield_change_bps REAL, feature_return REAL
            );
            CREATE TABLE forward_targets (
                instrument_id TEXT, decision_date TEXT, horizon_observations INTEGER,
                target_status TEXT, target_return REAL
            );
            INSERT INTO metadata VALUES ('source_processing_version', 'test-v1');
            INSERT INTO metadata VALUES ('source_inventory_fingerprint', 'abc');
            INSERT INTO metadata VALUES ('sample_upper_bound_inclusive', '2026-12-01');
            INSERT INTO metadata VALUES ('decision_timestamp_rule', '00:05 UTC; prior date only');
            INSERT INTO decision_points VALUES ('2020-01-02', '2020-01-02T00:05:00+00:00', 'test');
            INSERT INTO features VALUES ('US13W', '2020-01-02', 'FRESH_PREVIOUS_CALENDAR_DAY',
                'DATE_BASED_APPROXIMATION', '2020-01-01', 1, 0.1, 0.01);
            INSERT INTO features VALUES ('US5Y', '2020-01-02', 'FRESH_PREVIOUS_CALENDAR_DAY',
                'DATE_BASED_APPROXIMATION', '2020-01-01', 1, 0.2, 0.01);
            INSERT INTO features VALUES ('US10Y', '2020-01-02', 'FRESH_PREVIOUS_CALENDAR_DAY',
                'DATE_BASED_APPROXIMATION', '2020-01-01', 1, 0.3, 0.01);
            INSERT INTO forward_targets VALUES ('NASDAQ100_INDEX', '2020-01-02', 5, 'OK', 0.01);
        """)
        conn.commit()
        conn.close()

    def test_default_report_output_is_under_docs(self) -> None:
        self.assertEqual(
            DEFAULT_OUTPUT.parts[-5:],
            ("docs", "research", "global_macro_trading", "reports", "stage2_batch1_data_gate.md"),
        )

    def test_report_uses_lineage_and_matched_dates_without_repeating_stage0_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            processed = Path(tmp) / "processed.sqlite"
            panel = Path(tmp) / "panel.sqlite"
            self._processed_db(processed)
            self._panel_db(panel)
            report = build_report(processed, panel)

        self.assertIn("processed/panel lineage match: OK", report)
        self.assertIn("US13W age≤1d", report)
        self.assertIn("NASDAQ100_INDEX | H5 | 1 | 1 | 1", report)
        self.assertNotIn("US13W: total=", report)
        self.assertIn("Stage 0 already owns broad source-data quality", report)

    def test_report_blocks_b1b_when_volatility_fields_are_absent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            processed = Path(tmp) / "processed.sqlite"
            panel = Path(tmp) / "panel.sqlite"
            self._processed_db(processed)
            self._panel_db(panel)
            report = build_report(processed, panel)

        self.assertIn("explicit source-volatility feature columns: NONE", report)
        self.assertIn("explicit future-variance target columns: NONE", report)
        self.assertIn("B1-B status: BLOCKED", report)

    def test_lineage_mismatch_is_reported_as_blocking(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            processed = Path(tmp) / "processed.sqlite"
            panel = Path(tmp) / "panel.sqlite"
            self._processed_db(processed)
            self._panel_db(panel)
            conn = sqlite3.connect(panel)
            conn.execute("UPDATE metadata SET value='different' WHERE key='source_inventory_fingerprint'")
            conn.commit()
            conn.close()
            report = build_report(processed, panel)

        self.assertIn("MISMATCH — BLOCK BATCH 1", report)


if __name__ == "__main__":
    unittest.main()
