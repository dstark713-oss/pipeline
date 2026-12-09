from __future__ import annotations

import sqlite3
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from scripts.global_macro_research.commodity_roll_audit import (
    build_pairs,
    monthly_windows,
    run,
    valid_ohlc,
)


class CommodityRollAuditTests(unittest.TestCase):
    def make_row(self, day, close, volume=100.0, valid=True):
        return {
            "instrument_id": "BRENT_FUT_YAHOO",
            "timeframe": "1d",
            "candle_time": day.isoformat() + " 00:00:00",
            "candle_end": None,
            "open": close,
            "high": close + 1 if valid else close - 1,
            "low": close - 1,
            "close": close,
            "volume": volume,
            "turnover": None,
            "is_partial": 0,
            "source_payload": '{"Open": 100, "Volume": 100}',
        }

    def test_invalid_ohlc_breaks_return_continuity(self):
        start = date(2020, 1, 1)
        rows = [
            self.make_row(start, 100),
            self.make_row(start + timedelta(days=1), 101),
            self.make_row(start + timedelta(days=2), 102, valid=False),
            self.make_row(start + timedelta(days=3), 110),
            self.make_row(start + timedelta(days=4), 111),
        ]
        pairs = build_pairs(rows)
        self.assertEqual([(p["previous_date"], p["date"]) for p in pairs], [
            ("2020-01-01", "2020-01-02"),
            ("2020-01-04", "2020-01-05"),
        ])

    def test_valid_ohlc_requires_positive_prices_and_bounds(self):
        self.assertTrue(valid_ohlc(self.make_row(date(2020, 1, 1), 100)))
        self.assertFalse(valid_ohlc(self.make_row(date(2020, 1, 1), 100, valid=False)))
        row = self.make_row(date(2020, 1, 1), 100)
        row["close"] = 0
        self.assertFalse(valid_ohlc(row))

    def test_monthly_windows_do_not_bridge_invalid_rows(self):
        rows = []
        start = date(2020, 1, 1)
        invalid_day = date(2020, 1, 28)
        for i in range(45):
            day = start + timedelta(days=i)
            close = 100.0 if day < invalid_day else 150.0 + i * 0.1
            rows.append(self.make_row(day, close, valid=day != invalid_day))
        windows = monthly_windows(rows)
        self.assertTrue(windows)
        self.assertGreaterEqual(windows[0]["valid_ohlc_observations"], 1)
        # A naive filter-then-diff would fabricate a roughly 50% return across Jan 28.
        self.assertLess(abs(windows[0]["largest_abs_return_pct"]), 1.0)

    def test_monthly_window_handles_missing_post_boundary_volume(self):
        rows = []
        start = date(2020, 1, 1)
        for i in range(45):
            day = start + timedelta(days=i)
            volume = 100.0 if day.month == 1 else None
            rows.append(self.make_row(day, 100.0 + i * 0.1, volume=volume))
        windows = monthly_windows(rows)
        january = next(w for w in windows if w["boundary"] == "2020-01->2020-02")
        self.assertIsNotNone(january["pre_boundary_volume_median"])
        self.assertIsNone(january["post_boundary_volume_median"])
        self.assertIsNone(january["post_vs_pre_volume_median_ratio"])

    def test_run_reads_database_without_mutating_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "raw.sqlite"
            conn = sqlite3.connect(db)
            conn.executescript("""
                CREATE TABLE instruments (
                    instrument_id TEXT PRIMARY KEY, source TEXT, source_symbol TEXT,
                    series_role TEXT, has_volume INTEGER
                );
                CREATE TABLE candles (
                    instrument_id TEXT, timeframe TEXT, candle_time TEXT, candle_end TEXT,
                    open REAL, high REAL, low REAL, close REAL, volume REAL, turnover REAL,
                    is_partial INTEGER, source_payload TEXT
                );
            """)
            for instrument_id, symbol in (
                ("BRENT_FUT_YAHOO", "BZ=F"),
                ("GOLD_FUT_YAHOO", "GC=F"),
                ("COPPER_FUT_YAHOO", "HG=F"),
            ):
                conn.execute("INSERT INTO instruments VALUES (?,?,?,?,?)", (instrument_id, "yahoo", symbol, "continuous_futures", 1))
                for i in range(140):
                    day = date(2020, 1, 1) + timedelta(days=i)
                    close = 100.0 + i * 0.1
                    conn.execute(
                        "INSERT INTO candles VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                        (instrument_id, "1d", day.isoformat(), None, close, close + 1, close - 1,
                         close, 100.0 + i, None, 0,
                         '{"Open": 100, "High": 101, "Low": 99, "Close": 100, "Volume": 100}'),
                    )
            conn.commit()
            before = conn.execute("SELECT COUNT(*) FROM candles").fetchone()[0]
            conn.close()

            result = run(db)
            check = sqlite3.connect(db)
            after = check.execute("SELECT COUNT(*) FROM candles").fetchone()[0]
            check.close()

            self.assertTrue(result["read_only"])
            self.assertEqual(set(result["instruments"]), {
                "BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO"
            })
            self.assertEqual(before, after)
            self.assertEqual(result["instruments"]["BRENT_FUT_YAHOO"]["rows_total"], 140)


def parse_day(value):
    return date.fromisoformat(value[:10])


if __name__ == "__main__":
    unittest.main()
