import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

PROCESS_DIR = Path(__file__).resolve().parents[1]
if str(PROCESS_DIR) not in sys.path:
    sys.path.insert(0, str(PROCESS_DIR))

from process_dataset import classify, is_ohlc_valid, process


def row(instrument_id="SP500_INDEX", candle_time="2020-01-02", **overrides):
    data = {
        "instrument_id": instrument_id,
        "candle_time": candle_time,
        "is_partial": 0,
        "open": 100.0,
        "high": 105.0,
        "low": 95.0,
        "close": 102.0,
        "volume": None,
        "turnover": None,
    }
    data.update(overrides)
    return data


class ProcessDatasetTests(unittest.TestCase):
    def test_valid_ohlc(self):
        self.assertTrue(is_ohlc_valid(row()))
        self.assertFalse(is_ohlc_valid(row(high=99.0)))

    def test_approved_cutoffs_and_masks(self):
        self.assertEqual(
            classify(row("GOLD_FUT_YAHOO", "2011-12-30"))[:2],
            ("EXCLUDED", "GOLD_PRE_2012_CUTOFF"),
        )
        self.assertEqual(
            classify(row("COPPER_FUT_YAHOO", "2019-05-17"))[:2],
            ("MASKED", "COPPER_APPROVED_2019_05_17_MASK"),
        )
        self.assertEqual(
            classify(row("US13W", "2020-03-25"))[:2],
            ("MASKED", "US13W_MARCH_2020_ANOMALY"),
        )

    def test_crypto_weekends_and_official_moex_working_saturdays(self):
        self.assertEqual(classify(row("BTCUSDT_SPOT", "2020-01-04"))[0], "USABLE")
        working_saturdays = (
            "2016-02-20", "2018-04-28", "2018-06-09", "2018-12-29",
            "2021-02-20", "2024-04-27", "2024-11-02", "2024-12-28",
            "2025-11-01",
        )
        for day in working_saturdays:
            with self.subTest(day=day):
                status, reason, break_chain = classify(row("CNYRUB_TOM", day))
                self.assertEqual((status, reason, break_chain), ("USABLE", "OK", False))
        self.assertEqual(classify(row("IMOEX", "2026-10-03"))[:2],
                         ("EXCLUDED", "MOEX_WEEKEND_EVENT_NOT_DAILY_CLOSE"))
        self.assertTrue(classify(row("IMOEX", "2026-10-03"))[2])

    def test_cutoff_and_partial_rows_excluded(self):
        self.assertEqual(classify(row(candle_time="2026-12-02"))[:2],
                         ("EXCLUDED", "AFTER_SAMPLE_CUTOFF"))
        self.assertEqual(classify(row(is_partial=1) )[0:2],
                         ("EXCLUDED", "PARTIAL_BAR"))
        self.assertTrue(classify(row(is_partial=1))[2])
        self.assertTrue(classify(row(open=None, high=None, low=None, close=None))[2])
        self.assertFalse(classify(row("SP500_INDEX", "2020-01-04"))[2])
        self.assertFalse(classify(row("DXY", "2020-01-05",
                                      open=None, high=None, low=None, close=None))[2])

    def test_process_keeps_raw_immutable_and_masks_excluded_fields(self):
        with tempfile.TemporaryDirectory() as temp:
            raw_path = Path(temp) / "raw.sqlite"
            out_path = Path(temp) / "processed.sqlite"
            raw = sqlite3.connect(raw_path)
            raw.executescript("""
                CREATE TABLE instruments (
                    instrument_id TEXT PRIMARY KEY, source TEXT, source_symbol TEXT,
                    description TEXT, series_role TEXT, has_volume INTEGER
                );
                CREATE TABLE candles (
                    instrument_id TEXT, timeframe TEXT, candle_time TEXT, candle_end TEXT,
                    open REAL, high REAL, low REAL, close REAL, volume REAL, turnover REAL,
                    is_partial INTEGER, source_payload TEXT, fetched_at_utc TEXT
                );
                INSERT INTO instruments VALUES
                    ('BTCUSDT_SPOT','yahoo','BTC-USD','Bitcoin','price',1);
                INSERT INTO candles VALUES
                    ('BTCUSDT_SPOT','1d','2020-01-03','2020-01-03',100,105,95,102,1,NULL,0,'{}','now'),
                    ('BTCUSDT_SPOT','1d','2020-01-04','2020-01-04',102,108,100,106,1,NULL,0,'{}','now'),
                    ('BTCUSDT_SPOT','1d','2026-12-02','2026-12-02',106,110,104,108,1,NULL,0,'{"future_price":108}','now');
            """)
            raw.commit()
            before = raw.execute("SELECT COUNT(*) FROM candles").fetchone()[0]
            raw.close()

            process(raw_path, out_path)

            raw = sqlite3.connect(raw_path)
            self.assertEqual(raw.execute("SELECT COUNT(*) FROM candles").fetchone()[0], before)
            raw.close()

            out = sqlite3.connect(out_path)
            records = out.execute("""
                SELECT observation_date, status, close,
                       close_return_from_prev_observation, close_return_start_date,
                       continuity_segment, source_payload_sha256
                FROM observations ORDER BY observation_date
            """).fetchall()
            out.close()
            self.assertEqual(records[0][1], "USABLE")
            self.assertEqual(records[1][1], "USABLE")
            self.assertAlmostEqual(records[1][3], 106 / 102 - 1)
            self.assertEqual(records[1][4], "2020-01-03")
            self.assertEqual(records[1][5], 0)
            self.assertEqual(len(records), 2)
            self.assertEqual(len(records[0][6]), 64)
            schema_conn = sqlite3.connect(out_path)
            try:
                columns = {r[1] for r in schema_conn.execute(
                    "PRAGMA table_info(observations)"
                ).fetchall()}
            finally:
                schema_conn.close()
            self.assertIn("source_payload_sha256", columns)
            self.assertNotIn("source_payload", columns)
            self.assertNotIn("2026-12-02", [r[0] for r in records])


    def test_quality_placeholder_breaks_return_chain(self):
        with tempfile.TemporaryDirectory() as temp:
            raw_path = Path(temp) / "raw.sqlite"
            out_path = Path(temp) / "processed.sqlite"
            raw = sqlite3.connect(raw_path)
            raw.executescript("""
                CREATE TABLE instruments (
                    instrument_id TEXT PRIMARY KEY, source TEXT, source_symbol TEXT,
                    description TEXT, series_role TEXT, has_volume INTEGER
                );
                CREATE TABLE candles (
                    instrument_id TEXT, timeframe TEXT, candle_time TEXT, candle_end TEXT,
                    open REAL, high REAL, low REAL, close REAL, volume REAL, turnover REAL,
                    is_partial INTEGER, source_payload TEXT, fetched_at_utc TEXT
                );
                INSERT INTO instruments VALUES
                    ('BTCUSDT_SPOT','yahoo','BTC-USD','Bitcoin','price',1);
                INSERT INTO candles VALUES
                    ('BTCUSDT_SPOT','1d','2020-01-03','2020-01-03',100,105,95,102,1,NULL,0,'{}','now'),
                    ('BTCUSDT_SPOT','1d','2020-01-04','2020-01-04',NULL,NULL,NULL,NULL,0,NULL,0,'{}','now'),
                    ('BTCUSDT_SPOT','1d','2020-01-05','2020-01-05',110,115,105,112,1,NULL,0,'{}','now');
            """)
            raw.commit()
            raw.close()

            process(raw_path, out_path)

            out = sqlite3.connect(out_path)
            jan5 = out.execute("""
                SELECT status, close_return_from_prev_observation,
                       close_return_start_date, continuity_segment
                FROM observations WHERE observation_date='2020-01-05'
            """).fetchone()
            out.close()
            self.assertEqual(jan5, ("USABLE", None, None, 1))


    def test_official_moex_working_saturday_preserves_return_chain(self):
        with tempfile.TemporaryDirectory() as temp:
            raw_path = Path(temp) / "raw.sqlite"
            out_path = Path(temp) / "processed.sqlite"
            raw = sqlite3.connect(raw_path)
            raw.executescript("""
                CREATE TABLE instruments (
                    instrument_id TEXT PRIMARY KEY, source TEXT, source_symbol TEXT,
                    description TEXT, series_role TEXT, has_volume INTEGER
                );
                CREATE TABLE candles (
                    instrument_id TEXT, timeframe TEXT, candle_time TEXT, candle_end TEXT,
                    open REAL, high REAL, low REAL, close REAL, volume REAL, turnover REAL,
                    is_partial INTEGER, source_payload TEXT, fetched_at_utc TEXT
                );
                INSERT INTO instruments VALUES
                    ('CNYRUB_TOM','moex','CNYRUB_TOM','CNY/RUB TOM','price',0);
                INSERT INTO candles VALUES
                    ('CNYRUB_TOM','1d','2016-02-19','2016-02-19',100,105,95,100,1,NULL,0,'{}','now'),
                    ('CNYRUB_TOM','1d','2016-02-20','2016-02-20',101,106,96,101,1,NULL,0,'{}','now'),
                    ('CNYRUB_TOM','1d','2016-02-22','2016-02-22',102,107,97,102,1,NULL,0,'{}','now');
            """)
            raw.commit()
            raw.close()

            process(raw_path, out_path)

            out = sqlite3.connect(out_path)
            records = out.execute("""
                SELECT observation_date, status, close_return_from_prev_observation,
                       close_return_start_date, continuity_segment
                FROM observations ORDER BY observation_date
            """).fetchall()
            out.close()
            self.assertEqual([r[1] for r in records], ["USABLE", "USABLE", "USABLE"])
            self.assertEqual([r[4] for r in records], [0, 0, 0])
            self.assertIsNone(records[0][2])
            self.assertEqual(records[1][3], "2016-02-19")
            self.assertEqual(records[2][3], "2016-02-20")
            self.assertAlmostEqual(records[1][2], 0.01)
            self.assertAlmostEqual(records[2][2], 102 / 101 - 1)

    def test_volume_proxy_does_not_generate_close_returns(self):
        with tempfile.TemporaryDirectory() as temp:
            raw_path = Path(temp) / "raw.sqlite"
            out_path = Path(temp) / "processed.sqlite"
            raw = sqlite3.connect(raw_path)
            raw.executescript("""
                CREATE TABLE instruments (
                    instrument_id TEXT PRIMARY KEY, source TEXT, source_symbol TEXT,
                    description TEXT, series_role TEXT, has_volume INTEGER
                );
                CREATE TABLE candles (
                    instrument_id TEXT, timeframe TEXT, candle_time TEXT, candle_end TEXT,
                    open REAL, high REAL, low REAL, close REAL, volume REAL, turnover REAL,
                    is_partial INTEGER, source_payload TEXT, fetched_at_utc TEXT
                );
                INSERT INTO instruments VALUES
                    ('CNYRUBF','moex','CNYRUBF','Volume proxy','volume_proxy',1);
                INSERT INTO candles VALUES
                    ('CNYRUBF','1d','2020-01-02','2020-01-02',100,105,95,102,1000,10000,0,'{}','now'),
                    ('CNYRUBF','1d','2020-01-03','2020-01-03',102,108,100,106,1200,12000,0,'{}','now');
            """)
            raw.commit()
            raw.close()

            process(raw_path, out_path)

            out = sqlite3.connect(out_path)
            values = out.execute("""
                SELECT close_return_from_prev_observation,
                       close_change_from_prev_observation,
                       close_return_start_date, volume, turnover
                FROM observations WHERE observation_date='2020-01-03'
            """).fetchone()
            out.close()
            self.assertEqual(values, (None, None, None, 1200.0, 12000.0))


if __name__ == "__main__":
    unittest.main()
