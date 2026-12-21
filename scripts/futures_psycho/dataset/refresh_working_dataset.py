from __future__ import annotations

"""Refresh the working Global Macro SQL store and build a separate live proxy panel.

The frozen research panel (spot_proxy_panel.parquet) is never written here.
Current-session/partial candles remain in raw Global Macro SQL; the processed
working snapshot excludes partial bars from return features.
"""

import argparse
import sqlite3
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOWNLOADER = ROOT / "scripts" / "global_macro_research" / "downloads" / "downloader.py"
PROCESSOR = ROOT / "scripts" / "global_macro_research" / "process_dataset.py"
BUILDER = ROOT / "scripts" / "futures_psycho" / "dataset" / "01_build_spot_proxy_dataset.py"

RAW_DB = ROOT / "data" / "gm_dataset" / "global_macro.sqlite"
WORKING_PROCESSED_DB = ROOT / "data" / "gm_dataset" / "global_macro_working_processed.sqlite"
WORKING_REPORT = ROOT / "data" / "gm_dataset" / "working_processed_dataset_report.md"
STOCK_DB = ROOT / "data" / "processed" / "moex_daily_adjusted.sqlite"
WORKING_PARQUET = ROOT / "data" / "futures_psycho" / "spot_proxy_panel_working.parquet"
WORKING_METADATA = ROOT / "data" / "futures_psycho" / "spot_proxy_panel_working_metadata.json"


def run(command: list[str]) -> None:
    print("\n>", subprocess.list2cmdline(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def earliest_stored_date(path: Path) -> date | None:
    if not path.exists():
        return None
    uri = path.resolve().as_uri() + "?mode=ro"
    try:
        with sqlite3.connect(uri, uri=True) as conn:
            instrument_count = conn.execute(
                "SELECT COUNT(*) FROM instruments"
            ).fetchone()[0]
            row = conn.execute("""
                SELECT COUNT(*), MIN(last_date)
                FROM (
                    SELECT instrument_id, MAX(substr(candle_time, 1, 10)) AS last_date
                    FROM candles
                    WHERE timeframe='1d'
                    GROUP BY instrument_id
                )
            """).fetchone()
    except sqlite3.OperationalError:
        return None
    if not row or row[0] < instrument_count:
        return None
    return date.fromisoformat(row[1]) if row[1] else None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Refresh working Global Macro SQL and build an isolated working spot-proxy panel."
    )
    parser.add_argument(
        "--lookback-days", type=int, default=7,
        help="Calendar-day overlap to re-fetch so recent corrections and partial bars are upserted (default: 7).",
    )
    args = parser.parse_args()
    if args.lookback_days < 1:
        parser.error("--lookback-days must be at least 1")

    today = date.today()
    earliest = earliest_stored_date(RAW_DB)
    # Catch up from the oldest instrument's latest stored date, not merely
    # from today-lookback. This fills historical gaps before the first refresh.
    start = (earliest - timedelta(days=args.lookback_days)) if earliest else date(1990, 1, 1)
    print(f"Refreshing SQL from {start.isoformat()} through {today.isoformat()} "
          f"(earliest stored instrument date: {earliest or 'no existing candles'}).")

    # Stage 1: update raw working SQL only. Timestamp-keyed UPSERT preserves all
    # older rows and refreshes the overlap window, including today's partial bar.
    run([
        sys.executable, str(DOWNLOADER),
        "--from-date", start.isoformat(),
        "--till-date", today.isoformat(),
        "--db-path", str(RAW_DB),
        "--source", "all",
    ])

    # Stage 2: process into a separate working SQLite snapshot. The frozen
    # historical processor output and its 2026-12-01 default cutoff are untouched.
    run([
        sys.executable, str(PROCESSOR),
        "--raw-db", str(RAW_DB),
        "--output-db", str(WORKING_PROCESSED_DB),
        "--report", str(WORKING_REPORT),
        "--cutoff", today.isoformat(),
    ])

    # Stage 3: build a separate working Parquet. The research Parquet and its
    # metadata are deliberately not passed as output paths.
    run([
        sys.executable, str(BUILDER),
        "--stock-db", str(STOCK_DB),
        "--macro-db", str(WORKING_PROCESSED_DB),
        "--output", str(WORKING_PARQUET),
        "--metadata", str(WORKING_METADATA),
    ])

    print("\nWORKING REFRESH COMPLETE")
    print(f"Raw SQL (incrementally updated): {RAW_DB}")
    print(f"Working processed SQL:           {WORKING_PROCESSED_DB}")
    print(f"Working Parquet:                  {WORKING_PARQUET}")
    print(f"Working metadata:                 {WORKING_METADATA}")
    print("Frozen research Parquet was not modified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
