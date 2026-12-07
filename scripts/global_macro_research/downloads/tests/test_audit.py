from __future__ import annotations

import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

DOWNLOAD_DIR = Path(__file__).resolve().parents[1]
if str(DOWNLOAD_DIR) not in sys.path:
    sys.path.insert(0, str(DOWNLOAD_DIR))

from audit import audit_database, close_return_outliers, gaps, parse_date
from downloader import connect_db, register_instrument, CRYPTO_INSTRUMENTS, MOEX_INSTRUMENTS


class GlobalMacroAuditTests(unittest.TestCase):
    def test_parse_date_accepts_utc_and_naive_labels(self):
        self.assertEqual(parse_date("2026-12-07 00:00:00"), date(2026, 12, 7))
        self.assertEqual(parse_date("2026-12-07T05:00:00+00:00"), date(2026, 12, 7))
        self.assertIsNone(parse_date("not-a-date"))

    def test_weekday_gap_check_ignores_weekends(self):
        dates = [date(2026, 12, 4), date(2026, 12, 7)]
        self.assertEqual(gaps(dates), [])
        self.assertEqual(gaps(dates, include_weekends=True), ["2026-12-05", "2026-12-06"])

    def test_weekday_gap_check_reports_missing_weekday_candidate(self):
        dates = [date(2026, 12, 3), date(2026, 12, 7)]
        self.assertEqual(gaps(dates), ["2026-12-04"])

    def test_audit_is_read_only_and_marks_empty_expected_series_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "global_macro.sqlite"
            conn = connect_db(db_path)
            try:
                for item in (CRYPTO_INSTRUMENTS[0], MOEX_INSTRUMENTS[0]):
                    register_instrument(conn, item)
            finally:
                conn.close()

            before = db_path.stat().st_size
            report = audit_database(db_path)
            after = db_path.stat().st_size
            self.assertTrue(report["read_only"])
            self.assertEqual(before, after)
            self.assertEqual(report["overall_status"], "BLOCKED")
            btc = next(x for x in report["instruments"] if x["instrument_id"] == "BTCUSDT_SPOT")
            self.assertEqual(btc["rows"], 0)
            self.assertEqual(btc["status"], "BLOCKED")

    def test_robust_close_return_screen_flags_extreme_move_as_candidate(self):
        rows = []
        close = 100.0
        start = date(2025, 1, 1)
        for i in range(130):
            if i:
                move = 0.20 if i == 110 else (0.001 if i % 2 else -0.001)
                close *= 1.0 + move
            rows.append({"candle_time": (date.fromordinal(start.toordinal() + i)).isoformat(),
                         "close": close})
        candidates = close_return_outliers(rows)
        self.assertTrue(candidates)
        self.assertGreaterEqual(abs(candidates[0]["robust_z"]), 8.0)
        self.assertEqual(candidates[0]["scale_method"], "IQR_FALLBACK")

    def test_robust_close_return_screen_does_not_flag_constant_series(self):
        rows = []
        close = 100.0
        start = date(2025, 1, 1)
        for i in range(130):
            if i:
                close *= 1.001
            rows.append({"candle_time": (date.fromordinal(start.toordinal() + i)).isoformat(),
                         "close": close})
        self.assertEqual(close_return_outliers(rows), [])

    def test_missing_database_is_blocked_without_creating_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "missing.sqlite"
            report = audit_database(db_path)
            self.assertEqual(report["overall_status"], "BLOCKED")
            self.assertFalse(db_path.exists())


if __name__ == "__main__":
    unittest.main()
