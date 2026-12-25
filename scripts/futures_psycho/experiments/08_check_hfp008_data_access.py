from __future__ import annotations

"""H-FP-008 local-data access smoke test.

Checks only source paths, schemas, exact IMOEX/RGBI mappings, and small
coverage/count samples for the five diagnostic equities. It does not download,
refresh, rewrite databases, calculate hypothesis outcomes, or create a signal.
"""

import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MACRO_DB = ROOT / "data" / "gm_dataset" / "global_macro_working_processed.sqlite"
STOCK_DB = ROOT / "data" / "processed" / "moex_daily_adjusted.sqlite"
REPORT = ROOT / "docs" / "futures_psycho" / "HFP008_DATA_ACCESS_CHECK.md"

EXPECTED_PROCESSING_VERSION = "2026-12-14-mox-working-saturday-v5"
MACRO_IDS = ("IMOEX", "RGBI")
STOCK_IDS = ("SBER", "GAZP", "LKOH", "ROSN", "NVTK")
BOARDS = ("TQBR", "EQBR")
MIN_SAMPLE_ROWS = 500


def readonly_connection(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"Required local database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def table_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {
        str(row["name"]).lower()
        for row in conn.execute(f'PRAGMA table_info("{table}")').fetchall()
    }


def check_macro() -> dict:
    with readonly_connection(MACRO_DB) as conn:
        tables = {
            str(row["name"])
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        if not {"metadata", "observations"}.issubset(tables):
            raise RuntimeError(
                "Processed Global Macro DB must contain metadata and observations tables; "
                f"found {sorted(tables)}"
            )
        metadata = dict(conn.execute("SELECT key, value FROM metadata").fetchall())
        version = metadata.get("processing_version")
        if version != EXPECTED_PROCESSING_VERSION:
            raise RuntimeError(
                f"Global Macro processing version mismatch: expected "
                f"{EXPECTED_PROCESSING_VERSION}, got {version!r}"
            )
        required = {
            "instrument_id", "observation_date", "close",
            "status", "continuity_segment",
        }
        columns = table_columns(conn, "observations")
        if not required.issubset(columns):
            raise RuntimeError(
                f"observations schema missing columns: {sorted(required - columns)}"
            )

        result = {}
        for instrument_id in MACRO_IDS:
            rows = conn.execute(
                """
                SELECT COUNT(*) AS n, MIN(observation_date) AS first_date,
                       MAX(observation_date) AS last_date,
                       COUNT(DISTINCT continuity_segment) AS segments
                FROM observations
                WHERE instrument_id=? AND status='USABLE'
                  AND close IS NOT NULL AND CAST(close AS REAL)>0
                """,
                (instrument_id,),
            ).fetchone()
            n = int(rows["n"] or 0)
            if n < MIN_SAMPLE_ROWS:
                raise RuntimeError(
                    f"{instrument_id} has only {n} usable rows; minimum smoke-test "
                    f"coverage is {MIN_SAMPLE_ROWS}."
                )
            result[instrument_id] = {
                "usable_rows": n,
                "first_date": rows["first_date"],
                "last_date": rows["last_date"],
                "continuity_segments": int(rows["segments"] or 0),
            }

        overlap = conn.execute(
            """
            SELECT COUNT(*) FROM (
                SELECT i.observation_date
                FROM observations i
                JOIN observations b
                  ON b.observation_date=i.observation_date
                WHERE i.instrument_id='IMOEX' AND i.status='USABLE'
                  AND i.close IS NOT NULL AND CAST(i.close AS REAL)>0
                  AND b.instrument_id='RGBI' AND b.status='USABLE'
                  AND b.close IS NOT NULL AND CAST(b.close AS REAL)>0
            )
            """
        ).fetchone()[0]
        if int(overlap) < MIN_SAMPLE_ROWS:
            raise RuntimeError(
                f"IMOEX/RGBI exact-date overlap is only {overlap} rows; "
                f"minimum smoke-test coverage is {MIN_SAMPLE_ROWS}."
            )

    return {
        "database": str(MACRO_DB.relative_to(ROOT)),
        "processing_version": version,
        "series": result,
        "imoex_rgbi_exact_date_overlap": int(overlap),
    }


def check_stocks() -> dict:
    with readonly_connection(STOCK_DB) as conn:
        tables = {
            str(row["name"])
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        if "adjusted_daily_bars" not in tables:
            raise RuntimeError(
                "Adjusted MOEX DB is missing adjusted_daily_bars table."
            )
        required = {
            "secid", "tradedate", "boardid", "adjusted_close",
            "adjusted_volume", "value",
        }
        columns = table_columns(conn, "adjusted_daily_bars")
        if not required.issubset(columns):
            raise RuntimeError(
                "adjusted_daily_bars schema missing columns: "
                f"{sorted(required - columns)}"
            )

        result = {}
        marks = ",".join("?" for _ in BOARDS)
        for ticker in STOCK_IDS:
            row = conn.execute(
                f"""
                SELECT COUNT(*) AS n, MIN(tradedate) AS first_date,
                       MAX(tradedate) AS last_date,
                       COUNT(DISTINCT boardid) AS boards
                FROM adjusted_daily_bars
                WHERE UPPER(secid)=? AND UPPER(boardid) IN ({marks})
                  AND adjusted_close IS NOT NULL
                  AND CAST(adjusted_close AS REAL)>0
                """,
                (ticker, *BOARDS),
            ).fetchone()
            n = int(row["n"] or 0)
            if n < MIN_SAMPLE_ROWS:
                raise RuntimeError(
                    f"{ticker} has only {n} adjusted observations on approved boards; "
                    f"minimum smoke-test coverage is {MIN_SAMPLE_ROWS}."
                )
            result[ticker] = {
                "adjusted_rows_pre_dedup": n,
                "first_date": row["first_date"],
                "last_date": row["last_date"],
                "observed_boards": int(row["boards"] or 0),
            }

    return {
        "database": str(STOCK_DB.relative_to(ROOT)),
        "table": "adjusted_daily_bars",
        "approved_boards": list(BOARDS),
        "diagnostic_tickers": result,
    }


def write_report(macro: dict, stocks: dict) -> Path:
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    generated = datetime.now(timezone.utc).isoformat(timespec="seconds")
    lines = [
        "# H-FP-008 local-data access smoke test",
        "",
        f"- Generated UTC: {generated}",
        "- Status: PASS (local source access, schema and sample coverage only)",
        "- Full-history download: NOT RUN",
        "- Research calculations / outcome analysis: NOT RUN",
        "- Current signal: NOT CALCULATED",
        "- Databases: opened read-only; no database writes or refreshes",
        "",
        "## Global Macro working processed database",
        "",
        f"- Path: `{macro['database']}`",
        f"- Processing version: `{macro['processing_version']}`",
        f"- Exact-date IMOEX/RGBI overlap: {macro['imoex_rgbi_exact_date_overlap']}",
        "",
        "| Series | Usable rows | First date | Last date | Continuity segments |",
        "|---|---:|---|---|---:|",
    ]
    for series_id, item in macro["series"].items():
        lines.append(
            f"| {series_id} | {item['usable_rows']} | {item['first_date']} | "
            f"{item['last_date']} | {item['continuity_segments']} |"
        )
    lines.extend([
        "",
        "## Adjusted MOEX stock database",
        "",
        f"- Path: `{stocks['database']}`",
        f"- Table: `{stocks['table']}`",
        f"- Approved boards: {', '.join(stocks['approved_boards'])}",
        "",
        "| Ticker | Rows before board/date deduplication | First date | Last date | Boards observed |",
        "|---|---:|---|---|---:|",
    ])
    for ticker, item in stocks["diagnostic_tickers"].items():
        lines.append(
            f"| {ticker} | {item['adjusted_rows_pre_dedup']} | {item['first_date']} | "
            f"{item['last_date']} | {item['observed_boards']} |"
        )
    lines.extend([
        "",
        "## Interpretation and gate",
        "",
        "PASS proves only that the expected local files, tables, columns, exact series/tickers "
        "and a minimum sample of historical rows are accessible. It does not establish "
        "point-in-time index membership, validate every row, prove sufficient OOS event count, "
        "calculate the hypothesis, or support a signal.",
        "",
        "Owner review is required before the full frozen TEST + SIGNAL runner is implemented. "
        "If the coverage or mapping is not acceptable, revise the data design or mark the "
        "hypothesis INSUFFICIENT/BLOCKED; do not loosen the trigger after inspecting outcomes.",
        "",
    ])
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    return REPORT


def main() -> int:
    try:
        macro = check_macro()
        stocks = check_stocks()
        report = write_report(macro, stocks)
    except Exception as exc:
        print(f"[BLOCKED] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    print("[PASS] H-FP-008 local data access smoke test.")
    print(f"Report: {report.relative_to(ROOT)}")
    print("No full-history download, research outcome calculation, or signal was run.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
