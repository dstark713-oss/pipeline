from __future__ import annotations

import sys
import tempfile
import unittest
from unittest.mock import patch
from datetime import date, timedelta
from pathlib import Path

DOWNLOAD_DIR = Path(__file__).resolve().parents[1]
if str(DOWNLOAD_DIR) not in sys.path:
    sys.path.insert(0, str(DOWNLOAD_DIR))

from downloader import (
    CRYPTO_INSTRUMENTS,
    MOEX_INSTRUMENTS,
    YAHOO_INSTRUMENTS,
    connect_db,
    download_one,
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

    def test_crypto_history_uses_yahoo_symbols_under_existing_sql_ids(self):
        by_id = {item.instrument_id: item for item in CRYPTO_INSTRUMENTS}
        self.assertEqual(set(by_id), {"BTCUSDT_SPOT", "ETHUSDT_SPOT"})
        self.assertEqual(by_id["BTCUSDT_SPOT"].source, "yahoo")
        self.assertEqual(by_id["BTCUSDT_SPOT"].symbol, "BTC-USD")
        self.assertEqual(by_id["ETHUSDT_SPOT"].source, "yahoo")
        self.assertEqual(by_id["ETHUSDT_SPOT"].symbol, "ETH-USD")

    def test_crypto_upsert_replaces_existing_bybit_candles_in_place(self):
        with tempfile.TemporaryDirectory() as tmp:
            conn = connect_db(Path(tmp) / "test.sqlite")
            item = CRYPTO_INSTRUMENTS[0]
            try:
                register_instrument(conn, item)
                stamp = "2021-07-05 00:00:00"
                old = {
                    "candle_time": stamp, "candle_end": None,
                    "open": 100, "high": 110, "low": 90, "close": 105,
                    "volume": 1, "turnover": 100, "source_payload": "{\"source\":\"bybit\"}",
                }
                new = {**old, "open": 101, "close": 106,
                       "source_payload": "{\"source\":\"yahoo\"}"}
                store_candles(conn, item, [old])
                store_candles(conn, item, [new])
                rows = conn.execute(
                    "SELECT COUNT(*) AS n, open, close, source_payload FROM candles"
                ).fetchone()
                self.assertEqual(rows["n"], 1)
                self.assertEqual(rows["open"], 101)
                self.assertEqual(rows["close"], 106)
                self.assertIn("yahoo", rows["source_payload"])
            finally:
                conn.close()

    def test_crypto_refresh_preserves_history_and_upserts_only_returned_timestamps(self):
        with tempfile.TemporaryDirectory() as tmp:
            conn = connect_db(Path(tmp) / "test.sqlite")
            item = CRYPTO_INSTRUMENTS[0]
            try:
                register_instrument(conn, item)
                old = {
                    "candle_time": "2021-07-04 00:00:00", "candle_end": None,
                    "open": 100, "high": 110, "low": 90, "close": 105,
                    "volume": 1, "turnover": 100, "source_payload": "{\\"source\\":\\"legacy\\"}",
                }
                today = date.today().isoformat()
                fresh = {
                    "candle_time": today + " 00:00:00", "candle_end": None,
                    "open": 200, "high": 210, "low": 190, "close": 205,
                    "volume": 2, "turnover": None, "source_payload": "{\\"source\\":\\"yahoo\\"}",
                }
                store_candles(conn, item, [old])
                with patch("downloader.iter_yahoo_candles", return_value=iter([fresh])):
                    result = download_one(conn, item, (date.today() - timedelta(days=6)).isoformat(), today, 0)
                self.assertEqual(result["status"], "success")
                rows = conn.execute(
                    "SELECT candle_time, source_payload FROM candles WHERE instrument_id=? ORDER BY candle_time",
                    (item.instrument_id,),
                ).fetchall()
                self.assertEqual(len(rows), 2)
                self.assertEqual(rows[0]["candle_time"], "2021-07-04 00:00:00")
                self.assertIn("legacy", rows[0]["source_payload"])
                self.assertEqual(rows[1]["candle_time"], today + " 00:00:00")
                self.assertIn("yahoo", rows[1]["source_payload"])
            finally:
                conn.close()

    def test_date_range_validation(self):
        validate_dates("2020-01-01", "2020-01-02")
        with self.assertRaises(ValueError):
            validate_dates("2020-01-02", "2020-01-01")


if __name__ == "__main__":
    unittest.main()
