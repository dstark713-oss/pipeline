from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

DOWNLOAD_DIR = Path(__file__).resolve().parents[1]
if str(DOWNLOAD_DIR) not in sys.path:
    sys.path.insert(0, str(DOWNLOAD_DIR))

from moex_sessions import (
    classify_weekend_row,
    diagnose,
    next_observed_weekday,
    weekday_gap_ranges,
)
from downloader import connect_db, register_instrument, MOEX_INSTRUMENTS


class MoexSessionDiagnosticsTests(unittest.TestCase):
    def test_imoex_weekend_regime_boundaries(self):
        cases = [
            (date(2024, 12, 28), "HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW"),
            (date(2025, 4, 5), "WEEKEND_STOCK_TRADING_INDEX_SEMANTICS_UNVERIFIED"),
            (date(2025, 11, 1), "OFFICIAL_WORKING_SATURDAY_REGULAR_SESSION"),
            (date(2026, 1, 3), "IMOEX2_ADDITIONAL_SESSION_QUARANTINE"),
            (date(2026, 9, 26), "ALL_SESSION_INDEX_EVENT_MAP_FORWARD"),
        ]
        for day, expected in cases:
            with self.subTest(day=day):
                self.assertEqual(classify_weekend_row("IMOEX", day)[0], expected)

    def test_2025_working_saturday_is_regular_session_for_all_moex_series(self):
        for instrument_id in ("CNYRUB_TOM", "IMOEX", "RGBI", "CNYRUBF", "IMOEXF"):
            with self.subTest(instrument_id=instrument_id):
                regime, interpretation = classify_weekend_row(instrument_id, date(2025, 11, 1))
                self.assertEqual(regime, "OFFICIAL_WORKING_SATURDAY_REGULAR_SESSION")
                self.assertIn("working Saturday", interpretation)
        imoex_interpretation = classify_weekend_row("IMOEX", date(2025, 11, 1))[1]
        self.assertIn("2532.66", imoex_interpretation)

    def test_non_imoex_series_do_not_inherit_imoex2_rules(self):
        regime, interpretation = classify_weekend_row("CNYRUB_TOM", date(2026, 10, 3))
        self.assertEqual(regime, "WEEKEND_SESSION_SEMANTICS_UNVERIFIED")
        self.assertIn("specific instrument", interpretation)
        self.assertIn("do not infer", interpretation)

    def test_weekday_gap_ranges_include_trailing_candidate_dates(self):
        observed = {date(2026, 12, 4), date(2026, 12, 6)}
        self.assertEqual(
            weekday_gap_ranges(observed, coverage_end=date(2026, 12, 8)),
            [(date(2026, 12, 7), date(2026, 12, 8))],
        )

    def test_next_observed_weekday_mapping(self):
        observed = {
            date(2026, 9, 26),
            date(2026, 9, 27),
            date(2026, 9, 28),
            date(2026, 9, 29),
        }
        self.assertEqual(
            next_observed_weekday(date(2026, 9, 26), observed),
            date(2026, 9, 28),
        )
        self.assertIsNone(next_observed_weekday(date(2026, 9, 29), observed))

    def test_diagnostic_is_read_only_and_classifies_2025_working_saturday(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "global_macro.sqlite"
            conn = connect_db(db_path)
            try:
                imoex = next(item for item in MOEX_INSTRUMENTS if item.instrument_id == "IMOEX")
                register_instrument(conn, imoex)
                rows = [
                    ("2025-11-01 00:00:00", "2025-11-01 23:59:59", 2524.01, 2534.73, 2520.57, 2532.66,
                     {"open": 2524.01, "close": 2532.66, "high": 2534.73, "low": 2520.57, "value": 12293466422.52, "volume": 0}),
                    ("2026-09-26 00:00:00", "2026-09-26 23:59:58", 2276.94, 2279.38, 2273.99, 2279.01,
                     {"open": 2276.94, "close": 2279.01, "high": 2279.38, "low": 2273.99, "value": 3885399415.41, "volume": 0}),
                    ("2026-09-28 00:00:00", "2026-09-28 23:59:59", 2279.01, 2285.0, 2278.0, 2283.0,
                     {"open": 2279.01, "close": 2283.0, "high": 2285.0, "low": 2278.0, "value": 0, "volume": 0}),
                ]
                for stamp, end, o, h, low, close, payload in rows:
                    conn.execute(
                        """INSERT INTO candles (
                            instrument_id, timeframe, candle_time, candle_end,
                            open, high, low, close, volume, turnover, is_partial,
                            source_payload, fetched_at_utc
                        ) VALUES ('IMOEX', '1d', ?, ?, ?, ?, ?, ?, 0, 0, 0, ?, 'test')""",
                        (stamp, end, o, h, low, close, json.dumps(payload)),
                    )
                conn.commit()
            finally:
                conn.close()

            before = db_path.read_bytes()
            report = diagnose(db_path, coverage_end=date(2026, 9, 29))
            after = db_path.read_bytes()

            self.assertEqual(before, after)
            self.assertIn("OFFICIAL_WORKING_SATURDAY_REGULAR_SESSION", report)
            self.assertIn("2532.66", report)
            self.assertIn("regular official IMOEX session, not IMOEX2", report)
            self.assertIn("2026-09-28", report)
            self.assertIn("ALL_SESSION_INDEX_EVENT_MAP_FORWARD", report)
            self.assertIn("first following observed weekday IMOEX row", report)
            self.assertIn("Raw SQLite candles and source payloads are not modified.", report)
            self.assertIn("Candidate-gap coverage checked through: 2026-09-29", report)


if __name__ == "__main__":
    unittest.main()
