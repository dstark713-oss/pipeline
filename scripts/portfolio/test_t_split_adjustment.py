from __future__ import annotations

import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from scripts.portfolio.repair_t_split_adjustment import (
    ACTION_ID, apply_adjustment,
)


class TSplitAdjustmentTests(unittest.TestCase):
    def make_db(self, root: Path) -> Path:
        path = root / "adjusted.sqlite"
        # sqlite3.Connection.__exit__ commits/rolls back but does NOT close.
        # closing() is required so Windows can remove the temp directory.
        with closing(sqlite3.connect(path)) as conn:
            conn.execute("""
                CREATE TABLE adjusted_daily_bars (
                    secid TEXT, tradedate TEXT, boardid TEXT, close REAL,
                    adjusted_open REAL, adjusted_high REAL, adjusted_low REAL,
                    adjusted_close REAL, adjusted_volume REAL,
                    price_adjustment_factor REAL, volume_adjustment_factor REAL,
                    corporate_action_id TEXT, adjustment_status TEXT
                )
            """)
            conn.executemany("""
                INSERT INTO adjusted_daily_bars VALUES
                (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                ("T", "2026-04-10", "TQBR", 3200.0, 3180.0, 3220.0, 3170.0,
                 3200.0, 100.0, 1.0, 1.0, None, "UNADJUSTED_NO_ACTION"),
                ("T", "2026-04-17", "TQBR", 325.0, 321.0, 330.0, 319.0,
                 325.0, 1000.0, 1.0, 1.0, None, "UNADJUSTED_NO_ACTION"),
            ])
            conn.commit()
        return path

    def test_dry_run_does_not_mutate(self):
        with tempfile.TemporaryDirectory() as td:
            path = self.make_db(Path(td))
            audit = apply_adjustment(path, dry_run=True)
            self.assertEqual(audit["status"], "DRY_RUN_VALIDATED")
            with closing(sqlite3.connect(path)) as conn:
                close = conn.execute(
                    "SELECT adjusted_close FROM adjusted_daily_bars WHERE tradedate='2026-04-10'"
                ).fetchone()[0]
            self.assertEqual(close, 3200.0)

    def test_apply_adjusts_price_volume_and_preserves_raw(self):
        with tempfile.TemporaryDirectory() as td:
            path = self.make_db(Path(td))
            audit = apply_adjustment(path, dry_run=False)
            self.assertEqual(audit["status"], "APPLIED")
            self.assertAlmostEqual(audit["post_adjustment_boundary_ratio"], 320.0 / 325.0)
            with closing(sqlite3.connect(path)) as conn:
                row = conn.execute("""
                    SELECT close, adjusted_close, adjusted_volume,
                           price_adjustment_factor, volume_adjustment_factor,
                           corporate_action_id, adjustment_status
                    FROM adjusted_daily_bars WHERE tradedate='2026-04-10'
                """).fetchone()
            self.assertEqual(row[0], 3200.0)  # raw price remains untouched
            self.assertAlmostEqual(row[1], 320.0)
            self.assertAlmostEqual(row[2], 1000.0)
            self.assertAlmostEqual(row[3], 0.1)
            self.assertAlmostEqual(row[4], 10.0)
            self.assertEqual(row[5], ACTION_ID)
            self.assertEqual(row[6], "ADJUSTED")

    def test_second_apply_is_idempotent(self):
        with tempfile.TemporaryDirectory() as td:
            path = self.make_db(Path(td))
            apply_adjustment(path, dry_run=False)
            audit = apply_adjustment(path, dry_run=False)
            self.assertEqual(audit["status"], "ALREADY_APPLIED")

    def test_bad_scale_refuses_mutation(self):
        with tempfile.TemporaryDirectory() as td:
            path = self.make_db(Path(td))
            with closing(sqlite3.connect(path)) as conn:
                conn.execute("UPDATE adjusted_daily_bars SET close=3200 WHERE tradedate='2026-04-17'")
                conn.commit()
            with self.assertRaises(RuntimeError):
                apply_adjustment(path, dry_run=False)


if __name__ == "__main__":
    unittest.main()
