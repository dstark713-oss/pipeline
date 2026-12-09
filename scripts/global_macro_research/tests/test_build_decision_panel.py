import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_decision_panel import build


class DecisionPanelTests(unittest.TestCase):
    def make_processed_db(self, path):
        conn = sqlite3.connect(path)
        conn.executescript("""
            CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            INSERT INTO metadata VALUES ('processing_version','2026-12-09-fast-pass-v4');
            INSERT INTO metadata VALUES ('source_inventory_fingerprint','fixture');
            CREATE TABLE instruments (
                instrument_id TEXT PRIMARY KEY, source TEXT, source_symbol TEXT,
                description TEXT, series_role TEXT, has_volume INTEGER
            );
            INSERT INTO instruments VALUES
                ('BTCUSDT_SPOT','yahoo','BTC-USD','Bitcoin','price',1),
                ('ETHUSDT_SPOT','yahoo','ETH-USD','Ethereum','price',1),
                ('SP500_INDEX','yahoo','^GSPC','S&P 500','price',0),
                ('CNYRUBF','moex','CNYRUBF','CNY/RUB volume proxy','volume_proxy',1),
                ('BRENT_FUT_YAHOO','yahoo','BZ=F','Brent continuous future','futures_vendor_series',1);
            CREATE TABLE observations (
                instrument_id TEXT NOT NULL, observation_date TEXT NOT NULL,
                source_candle_time TEXT NOT NULL, candle_end TEXT,
                open REAL, high REAL, low REAL, close REAL,
                volume REAL, turnover REAL, status TEXT NOT NULL, reason_code TEXT NOT NULL,
                close_return_from_prev_observation REAL,
                close_change_from_prev_observation REAL,
                yield_change_bps_from_prev_observation REAL,
                close_return_start_date TEXT, calendar_gap_days INTEGER,
                continuity_segment INTEGER NOT NULL, source_payload_sha256 TEXT,
                processing_version TEXT NOT NULL,
                PRIMARY KEY (instrument_id, source_candle_time)
            );
        """)
        rows = [
            ("BTCUSDT_SPOT","2020-01-01",100.0,"USABLE","OK",None,0),
            ("BTCUSDT_SPOT","2020-01-02",110.0,"USABLE","OK","2020-01-01",0),
            ("BTCUSDT_SPOT","2020-01-03",None,"MASKED","OHLC_BOUND_VIOLATION",None,0),
            ("BTCUSDT_SPOT","2020-01-04",121.0,"USABLE","OK",None,1),
            ("BTCUSDT_SPOT","2020-01-05",133.1,"USABLE","OK","2020-01-04",1),
            ("ETHUSDT_SPOT","2020-01-03",100.0,"USABLE","OK",None,0),
            ("ETHUSDT_SPOT","2020-01-04",110.0,"USABLE","OK","2020-01-03",0),
            ("ETHUSDT_SPOT","2020-01-05",121.0,"USABLE","OK","2020-01-04",0),
            ("ETHUSDT_SPOT","2020-01-06",200.0,"USABLE","OK","2020-01-05",0),
            ("SP500_INDEX","2020-01-01",100.0,"USABLE","OK",None,0),
            ("SP500_INDEX","2020-01-02",101.0,"USABLE","OK","2020-01-01",0),
            ("SP500_INDEX","2020-01-03",102.0,"USABLE","OK","2020-01-02",0),
            ("SP500_INDEX","2020-01-06",103.0,"USABLE","OK","2020-01-03",0),
            ("CNYRUBF","2020-01-01",50.0,"USABLE","OK",None,0),
            ("CNYRUBF","2020-01-02",51.0,"USABLE","OK","2020-01-01",0),
            ("CNYRUBF","2020-01-03",52.0,"USABLE","OK","2020-01-02",0),
            ("BRENT_FUT_YAHOO","2020-01-01",60.0,"USABLE","OK",None,0),
            ("BRENT_FUT_YAHOO","2020-01-02",61.0,"USABLE","OK","2020-01-01",0),
            ("BRENT_FUT_YAHOO","2020-01-03",62.0,"USABLE","OK","2020-01-02",0),
        ]
        previous_close = {}
        for iid, day, close, status, reason, start, segment in rows:
            o = close
            prior_close = previous_close.get(iid)
            close_return = (close / prior_close - 1.0
                            if start and close is not None and prior_close not in (None, 0)
                            else None)
            conn.execute("""
                INSERT INTO observations VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                )
            """, (
                iid, day, day, day, o, o, o, close,
                (100.0 if iid == "CNYRUBF" and day == "2020-01-01" else
                 110.0 if iid == "CNYRUBF" and day == "2020-01-02" else
                 120.0 if iid == "CNYRUBF" and day == "2020-01-03" else None),
                (1000.0 if iid == "CNYRUBF" and day == "2020-01-01" else
                 1100.0 if iid == "CNYRUBF" and day == "2020-01-02" else
                 1200.0 if iid == "CNYRUBF" and day == "2020-01-03" else None),
                status, reason, close_return, None, None,
                start, 1 if start else None, segment, "a" * 64, "fixture"
            ))
            if status != "USABLE" or close is None:
                previous_close.pop(iid, None)
            else:
                previous_close[iid] = close
        conn.commit()
        conn.close()

    def test_strict_decision_cutoff_and_delayed_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "processed.sqlite"
            output = root / "panel.sqlite"
            report = root / "report.md"
            self.make_processed_db(source)
            build(source, output, report)

            conn = sqlite3.connect(output)
            feature = conn.execute("""
                SELECT source_observation_date, feature_age_days, feature_close
                FROM features
                WHERE instrument_id='BTCUSDT_SPOT' AND decision_date='2020-01-02'
            """).fetchone()
            target = conn.execute("""
                SELECT target_status, target_start_close_date, target_end_close_date,
                       target_return
                FROM forward_targets
                WHERE instrument_id='BTCUSDT_SPOT'
                  AND decision_date='2020-01-02' AND horizon_observations=1
            """).fetchone()
            broken_target = conn.execute("""
                SELECT target_status, target_start_close_date, target_end_close_date,
                       target_return
                FROM forward_targets
                WHERE instrument_id='BTCUSDT_SPOT'
                  AND decision_date='2020-01-03' AND horizon_observations=1
            """).fetchone()
            conn.close()

            # Jan 2's own close is not available to the Jan 2 00:05 decision,
            # but it is the first future close and must be included in H=1.
            self.assertEqual(feature, ("2020-01-01", 1, 100.0))
            self.assertEqual(target[:3], ("OK", "2020-01-01", "2020-01-02"))
            self.assertAlmostEqual(target[3], 0.1)
            # A mask between the last known close and first future close breaks the target.
            self.assertEqual(broken_target[:3], ("CONTINUITY_BREAK", "2020-01-02", "2020-01-04"))
            self.assertIsNone(broken_target[3])

    def test_panel_includes_60_observation_forward_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "processed.sqlite"
            output = root / "panel.sqlite"
            report = root / "report.md"
            self.make_processed_db(source)
            build(source, output, report)

            conn = sqlite3.connect(output)
            horizons = {row[0] for row in conn.execute(
                "SELECT DISTINCT horizon_observations FROM forward_targets"
            )}
            status = conn.execute("""
                SELECT target_status FROM forward_targets
                WHERE instrument_id='SP500_INDEX'
                  AND decision_date='2020-01-02' AND horizon_observations=60
            """).fetchone()[0]
            conn.close()
            self.assertEqual(horizons, {1, 5, 20, 60})
            self.assertEqual(status, "NO_FUTURE_HORIZON")

    def test_monday_crypto_weekend_return_is_separate_and_interval_labelled(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "processed.sqlite"
            output = root / "panel.sqlite"
            report = root / "report.md"
            self.make_processed_db(source)
            build(source, output, report)

            conn = sqlite3.connect(output)
            row = conn.execute("""
                SELECT source_observation_date, feature_close,
                       feature_return, feature_change_start_date, feature_change_end_date,
                       crypto_weekend_return, crypto_weekend_start_date,
                       crypto_weekend_end_date, crypto_weekend_interval_days,
                       crypto_weekend_status
                FROM features
                WHERE instrument_id='ETHUSDT_SPOT' AND decision_date='2020-01-06'
            """).fetchone()
            conn.close()

            # The Monday-labelled close (200) is not available at 00:05 UTC.
            self.assertEqual(row[:2], ("2020-01-05", 121.0))
            # Ordinary daily return remains Sunday's Saturday-to-Sunday move (+10%).
            self.assertAlmostEqual(row[2], 0.1)
            self.assertEqual(row[3:5], ("2020-01-04", "2020-01-05"))
            # The separate weekend feature captures Friday-to-Sunday (+21%).
            self.assertAlmostEqual(row[5], 0.21)
            self.assertEqual(row[6:10], ("2020-01-03", "2020-01-05", 3, "OK"))

    def test_calendar_does_not_call_weekday_absence_a_holiday(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "processed.sqlite"
            output = root / "panel.sqlite"
            report = root / "report.md"
            self.make_processed_db(source)
            build(source, output, report)

            conn = sqlite3.connect(output)
            saturday = conn.execute("""
                SELECT state FROM calendar
                WHERE instrument_id='SP500_INDEX' AND calendar_date='2020-01-04'
            """).fetchone()[0]
            monday = conn.execute("""
                SELECT state FROM calendar
                WHERE instrument_id='SP500_INDEX' AND calendar_date='2020-01-07'
            """).fetchone()[0]
            conn.close()
            self.assertEqual(saturday, "CLOSED_WEEKEND")
            self.assertEqual(monday, "NO_OBSERVATION_UNRESOLVED")


    def test_volume_proxy_never_becomes_a_price_predictor(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "processed.sqlite"
            output = root / "panel.sqlite"
            report = root / "report.md"
            self.make_processed_db(source)
            build(source, output, report)

            conn = sqlite3.connect(output)
            feature = conn.execute("""
                SELECT pit_eligibility, feature_close, feature_volume, feature_return
                FROM features
                WHERE instrument_id='CNYRUBF' AND decision_date='2020-01-02'
            """).fetchone()
            target = conn.execute("""
                SELECT target_status, target_return
                FROM forward_targets
                WHERE instrument_id='CNYRUBF'
                  AND decision_date='2020-01-02' AND horizon_observations=1
            """).fetchone()
            conn.close()
            self.assertEqual(feature, ("VOLUME_PROXY_ONLY", None, 100.0, None))
            self.assertEqual(target, ("VOLUME_PROXY_NO_PRICE_TARGET", None))


    def test_continuous_future_targets_use_vendor_assumption_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "processed.sqlite"
            output = root / "panel.sqlite"
            report = root / "report.md"
            self.make_processed_db(source)
            build(source, output, report)

            conn = sqlite3.connect(output)
            feature = conn.execute("""
                SELECT pit_eligibility, feature_close
                FROM features
                WHERE instrument_id='BRENT_FUT_YAHOO' AND decision_date='2020-01-02'
            """).fetchone()
            target = conn.execute("""
                SELECT target_status, target_return
                FROM forward_targets
                WHERE instrument_id='BRENT_FUT_YAHOO'
                  AND decision_date='2020-01-02' AND horizon_observations=1
            """).fetchone()
            conn.close()
            self.assertEqual(feature, ("UNVALIDATED_VENDOR_ROLL", 60.0))
            self.assertEqual(target[0], "VENDOR_CONTINUOUS_ASSUMPTION")
            self.assertAlmostEqual(target[1], 61.0 / 60.0 - 1.0)


if __name__ == "__main__":
    unittest.main()
