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
            CREATE TABLE observations (
                instrument_id TEXT, observation_date TEXT, status TEXT, close REAL,
                yield_change_bps_from_prev_observation REAL
            );
            INSERT INTO metadata VALUES ('processing_version', 'test-v1');
            INSERT INTO metadata VALUES ('sample_upper_bound_inclusive', '2026-12-01');
            INSERT INTO metadata VALUES ('source_inventory_fingerprint', 'abc');
            INSERT INTO observations VALUES ('US13W', '2020-01-01', 'USABLE', 4.5, 0.1);
            INSERT INTO observations VALUES ('NASDAQ100_INDEX', '2020-01-01', 'USABLE', 100.0, NULL);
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
                feature_yield_change_bps REAL, feature_change_interval_days INTEGER
            );
            CREATE TABLE forward_targets (
                instrument_id TEXT, decision_date TEXT, horizon_observations INTEGER,
                target_status TEXT, target_return REAL, target_start_close_date TEXT,
                target_end_close_date TEXT
            );
            INSERT INTO metadata VALUES ('source_processing_version', 'test-v1');
            INSERT INTO metadata VALUES ('source_inventory_fingerprint', 'abc');
            INSERT INTO metadata VALUES ('sample_upper_bound_inclusive', '2026-12-01');
            INSERT INTO metadata VALUES ('decision_timestamp_rule', '00:05 UTC');
            INSERT INTO decision_points VALUES ('2020-01-02', '2020-01-02T00:05:00+00:00', 'test');
            INSERT INTO features VALUES ('US13W', '2020-01-02', 'FRESH_PREVIOUS_CALENDAR_DAY',
                'DATE_BASED_APPROXIMATION', '2020-01-01', 1, 0.1, 1);
            INSERT INTO forward_targets VALUES ('NASDAQ100_INDEX', '2020-01-02', 5,
                'OK', 0.01, '2020-01-01', '2020-01-08');
        """)
        conn.commit()
        conn.close()

    def test_default_report_output_is_under_docs(self) -> None:
        self.assertEqual(DEFAULT_OUTPUT.parts[-5:], ("docs", "research", "global_macro_trading", "reports", "stage2_batch1_data_gate.md"))

    def test_report_contains_rate_and_target_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            processed = Path(tmp) / "processed.sqlite"
            panel = Path(tmp) / "panel.sqlite"
            self._processed_db(processed)
            self._panel_db(panel)
            report = build_report(processed, panel)

        self.assertIn("US13W", report)
        self.assertIn("feature_yield_change_bps", report)
        self.assertIn("NASDAQ100_INDEX H5", report)
        self.assertIn("DATE_BASED_APPROXIMATION", report)
        self.assertIn("does not train models", report)


if __name__ == "__main__":
    unittest.main()
