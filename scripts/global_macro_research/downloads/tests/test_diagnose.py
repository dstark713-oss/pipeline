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

from diagnose import diagnose, weekday_gaps, commodity_close_discontinuities
from downloader import connect_db, register_instrument, CRYPTO_INSTRUMENTS, MOEX_INSTRUMENTS, YAHOO_INSTRUMENTS


class FocusedDiagnosticsTests(unittest.TestCase):
    def test_report_is_read_only_and_contains_full_source_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "global_macro.sqlite"
            conn = connect_db(db_path)
            try:
                item = MOEX_INSTRUMENTS[1]  # IMOEX
                register_instrument(conn, item)
                conn.execute(
                    """INSERT INTO candles (
                        instrument_id, timeframe, candle_time, candle_end,
                        open, high, low, close, volume, turnover, is_partial,
                        source_payload, fetched_at_utc
                    ) VALUES (?, '1d', ?, ?, ?, ?, ?, ?, NULL, NULL, 0, ?, 'test')""",
                    (
                        item.instrument_id, "2000-01-08 00:00:00", "2000-01-08 23:59:59",
                        10.0, 9.0, 8.0, 11.0,
                        json.dumps({"begin": "2000-01-08", "end": "2000-01-08T23:59:59", "vendor": "test"}),
                    ),
                )
                for instrument_id, stamp in (("US10Y", "2020-01-20 05:00:00"), ("VIX", "2020-01-20 05:00:00")):
                    item = next(x for x in YAHOO_INSTRUMENTS if x.instrument_id == instrument_id)
                    register_instrument(conn, item)
                    conn.execute(
                        """INSERT INTO candles (
                            instrument_id, timeframe, candle_time, candle_end,
                            open, high, low, close, volume, turnover, is_partial,
                            source_payload, fetched_at_utc
                        ) VALUES (?, '1d', ?, NULL, NULL, NULL, NULL, NULL, NULL, NULL, 0, ?, 'test')""",
                        (instrument_id, stamp, json.dumps({"Open": None, "High": None, "Low": None, "Close": None, "Volume": 0.0})),
                    )
                conn.commit()
            finally:
                conn.close()

            before = db_path.read_bytes()
            report = diagnose(db_path)
            after = db_path.read_bytes()

            self.assertEqual(before, after)
            self.assertIn("# Global Macro Dataset: Detailed Data-Quality Diagnostics", report)
            self.assertIn("HIGH_BELOW_OPEN", report)
            self.assertIn("HIGH_BELOW_CLOSE", report)
            self.assertIn("2000-01-08T23:59:59", report)
            self.assertIn('"vendor": "test"', report)
            self.assertIn("MOEX weekend observations with source payload", report)
            self.assertIn("Corrected crypto weekend coverage", report)
            self.assertIn("US yield-index and VIX NULL OHLC rows", report)
            self.assertIn("US10Y: 1 NULL OHLC rows", report)
            self.assertIn("VIX: 1 NULL OHLC rows", report)

    def test_commodity_discontinuities_do_not_bridge_invalid_candles(self):
        rows = []
        price = 100.0
        first = date(2020, 1, 1)
        for index in range(130):
            if index == 70:
                price *= 1.25
            stamp = date.fromordinal(first.toordinal() + index).isoformat()
            rows.append({
                "candle_time": f"{stamp} 00:00:00",
                "open": price, "high": price * 1.01,
                "low": price * 0.99, "close": price,
            })
            # Small deterministic variation keeps the robust scale estimable;
            # the +25% jump at index 70 remains an unmistakable outlier.
            price *= (1.0005, 1.0010, 1.0015)[index % 3]
        rows[50]["high"] = rows[50]["close"] * 0.5
        candidates = commodity_close_discontinuities(rows)
        candidate_dates = {item["candle_time"][:10] for item in candidates}
        self.assertNotIn(rows[50]["candle_time"][:10], candidate_dates)
        self.assertNotIn(rows[51]["candle_time"][:10], candidate_dates)
        self.assertIn(rows[70]["candle_time"][:10], candidate_dates)

    def test_commodity_discontinuities_return_no_candidates_when_robust_scale_is_degenerate(self):
        rows = []
        price = 100.0
        first = date(2020, 1, 1)
        for index in range(130):
            stamp = date.fromordinal(first.toordinal() + index).isoformat()
            rows.append({
                "candle_time": f"{stamp} 00:00:00",
                "open": price, "high": price * 1.01,
                "low": price * 0.99, "close": price,
            })
            price *= 1.001
        self.assertEqual(commodity_close_discontinuities(rows), [])

    def test_weekday_gaps_are_compressed_without_claiming_exchange_holidays(self):
        rows = [
            {"candle_time": "2024-01-08 00:00:00"},  # Monday
            {"candle_time": "2024-01-11 00:00:00"},  # Thursday
        ]
        self.assertEqual(weekday_gaps(rows), [(date(2024, 1, 9), date(2024, 1, 10))])

    def test_yield_series_is_described_as_level_not_asset_price(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "global_macro.sqlite"
            conn = connect_db(db_path)
            conn.close()
            report = diagnose(db_path)
            self.assertIn("not ordinary asset-price returns", report)
            self.assertIn("basis points", report)

    def test_crypto_instrument_registration_is_unchanged(self):
        self.assertEqual(len(CRYPTO_INSTRUMENTS), 2)
        self.assertEqual(CRYPTO_INSTRUMENTS[0].instrument_id, "BTCUSDT_SPOT")


if __name__ == "__main__":
    unittest.main()
