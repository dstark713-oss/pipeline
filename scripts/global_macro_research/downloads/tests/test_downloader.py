from __future__ import annotations

import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

DOWNLOAD_DIR = Path(__file__).resolve().parents[1]
if str(DOWNLOAD_DIR) not in sys.path:
    sys.path.insert(0, str(DOWNLOAD_DIR))

from downloader import (
    MOEX_INSTRUMENTS,
    YAHOO_INSTRUMENTS,
    connect_db,
    register_instrument,
    store_candles,
    validate_dates,
)


class GlobalMacroDownloaderTests(unittest.TestCase):
    def test_database_schema_is_created_in_isolated_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "gm_dataset.sqlite"
            conn = connect_db(path)
            try:
                tables = {
                    row["name"] for row in
                    conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
                }
                self.assertTrue({"instruments", "candles", "download_runs"} <= tables)
            finally:
                conn.close()

    def test_candle_upsert_is_idempotent_by_instrument_timeframe_timestamp(self):
        with tempfile.TemporaryDirectory() as tmp:
            conn = connect_db(Path(tmp) / "test.sqlite")
            item = MOEX_INSTRUMENTS[0]
            try:
                register_instrument(conn, item)
                candle = {
                    "candle_time": (date.today() - timedelta(days=10)).isoformat() + " 00:00:00",
                    "candle_end": None,
                    "open": 90, "high": 92, "low": 89, "close": 91,
                    "volume": None, "turnover": None, "source_payload": "{}",
                }
                first = store_candles(conn, item, [candle])
                second = store_candles(conn, item, [candle])
                self.assertEqual(first[0], 1)
                self.assertEqual(second[0], 1)
                self.assertEqual(
                    conn.execute("SELECT COUNT(*) FROM candles").fetchone()[0], 1
                )
                row = conn.execute("SELECT volume, turnover FROM candles").fetchone()
                self.assertIsNone(row["volume"])
                self.assertIsNone(row["turnover"])
            finally:
                conn.close()

    def test_spot_and_volume_proxy_are_separate_series(self):
        by_id = {item.instrument_id: item for item in MOEX_INSTRUMENTS}
        self.assertFalse(by_id["CNYRUB_TOM"].has_volume)
        self.assertFalse(by_id["IMOEX"].has_volume)
        self.assertTrue(by_id["CNYRUBF"].has_volume)
        self.assertTrue(by_id["IMOEXF"].has_volume)
        self.assertEqual(by_id["CNYRUBF"].series_role, "volume_proxy")
        self.assertEqual(by_id["IMOEXF"].series_role, "volume_proxy")

    def test_yahoo_commodity_futures_are_included_as_separate_vendor_series(self):
        by_id = {item.instrument_id: item for item in YAHOO_INSTRUMENTS}
        expected = {
            "BRENT_FUT_YAHOO": "BZ=F",
            "GOLD_FUT_YAHOO": "GC=F",
            "COPPER_FUT_YAHOO": "HG=F",
        }
        for instrument_id, symbol in expected.items():
            self.assertIn(instrument_id, by_id)
            self.assertEqual(by_id[instrument_id].symbol, symbol)
            self.assertEqual(by_id[instrument_id].series_role, "futures_vendor_series")
            self.assertTrue(by_id[instrument_id].has_volume)

    def test_date_range_validation(self):
        validate_dates("2020-01-01", "2020-01-02")
        with self.assertRaises(ValueError):
            validate_dates("2020-01-02", "2020-01-01")


if __name__ == "__main__":
    unittest.main()
