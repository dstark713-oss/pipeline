from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

DOWNLOAD_DIR = Path(__file__).resolve().parents[1]
if str(DOWNLOAD_DIR) not in sys.path:
    sys.path.insert(0, str(DOWNLOAD_DIR))

from diagnose import diagnose
from downloader import connect_db, register_instrument, CRYPTO_INSTRUMENTS, MOEX_INSTRUMENTS


class FocusedDiagnosticsTests(unittest.TestCase):
    def test_report_is_markdown_and_does_not_modify_database(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "global_macro.sqlite"
            conn = connect_db(db_path)
            try:
                for item in (CRYPTO_INSTRUMENTS[0], MOEX_INSTRUMENTS[0]):
                    register_instrument(conn, item)
            finally:
                conn.close()

            before = db_path.stat().st_size
            report = diagnose(db_path)
            after = db_path.stat().st_size

            self.assertEqual(before, after)
            self.assertIn("# Global Macro Dataset: Focused Diagnostics", report)
            self.assertIn("Corrected crypto weekend coverage", report)
            self.assertIn("US13W", report)
            self.assertNotIn('"audit_version"', report)

    def test_yield_series_is_described_as_level_not_asset_price(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "global_macro.sqlite"
            conn = connect_db(db_path)
            conn.close()
            report = diagnose(db_path)
            self.assertIn("not an ordinary asset price", report)
            self.assertIn("basis points", report)


if __name__ == "__main__":
    unittest.main()
