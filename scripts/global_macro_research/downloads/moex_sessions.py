from __future__ import annotations

import argparse
import json
import sqlite3
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

from downloader import DB_PATH, PROJECT_ROOT

MOEX_INSTRUMENTS = ("CNYRUB_TOM", "IMOEX", "RGBI", "CNYRUBF", "IMOEXF")
WEEKEND_STOCK_TRADING_START = date(2025, 3, 1)
IMOEX2_ADDITIONAL_SESSION_START = date(2025, 6, 28)
ALL_SESSION_INDEX_START = date(2026, 9, 26)
KNOWN_IDENTITY_KEYS = {
    "symbol", "secid", "ticker", "index", "name", "security",
    "instrument", "board", "market", "session", "tradingsession",
}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Read-only diagnostics for MOEX weekend labels, session regimes and calendar gaps."
    )
    parser.add_argument("--db-path", default=str(DB_PATH))
    parser.add_argument(
        "--coverage-end",
        help="Last date to check for candidate weekday gaps (YYYY-MM-DD; default: yesterday).",
    )
    parser.add_argument(
        "--output",
        default="docs/research/global_macro_trading/reports/moex_session_diagnostics.md",
    )
    return parser.parse_args()


def parse_date(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).date()
    except (TypeError, ValueError):
        return None


def open_readonly(path: Path):
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def safe_cell(value):
    return str(value).replace("|", r"\|").replace("\n", " ").replace("\r", " ")


def table(headers, rows):
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend("| " + " | ".join(safe_cell(value) for value in row) + " |" for row in rows)
    return lines


def payload_identity(payload):
    if not payload:
        return "not present"
    try:
        data = json.loads(payload)
    except (TypeError, json.JSONDecodeError):
        return "payload is not valid JSON"
    if not isinstance(data, dict):
        return "payload has no top-level identity object"
    found = {str(key): value for key, value in data.items() if str(key).lower() in KNOWN_IDENTITY_KEYS}
    return json.dumps(found, ensure_ascii=False, sort_keys=True) if found else "no symbol/secid/session identity fields"


def classify_weekend_row(instrument_id: str, day: date):
    if day == date(2025, 11, 1):
        if instrument_id == "IMOEX":
            return (
                "OFFICIAL_WORKING_SATURDAY_REGULAR_SESSION",
                "MOEX officially designated 2025-11-01 a working Saturday with normal trading on all markets. The stored IMOEX close 2532.66 independently matches the Bank of Russia daily index table; classify as the regular official IMOEX session, not IMOEX2.",
            )
        return (
            "OFFICIAL_WORKING_SATURDAY_REGULAR_SESSION",
            "MOEX officially designated 2025-11-01 a working Saturday with normal trading on all markets; this is not an additional weekend session.",
        )

    if instrument_id != "IMOEX":
        if day >= WEEKEND_STOCK_TRADING_START:
            return (
                "WEEKEND_SESSION_SEMANTICS_UNVERIFIED",
                "Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets.",
            )
        return (
            "HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW",
            "Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied.",
        )

    if day >= ALL_SESSION_INDEX_START:
        return (
            "ALL_SESSION_INDEX_EVENT_MAP_FORWARD",
            "MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date.",
        )
    if day >= IMOEX2_ADDITIONAL_SESSION_START:
        return (
            "IMOEX2_ADDITIONAL_SESSION_QUARANTINE",
            "Additional-session/weekend index calculation belongs to the IMOEX2 regime; official IMOEX close remains the main-session close.",
        )
    if day >= WEEKEND_STOCK_TRADING_START:
        return (
            "WEEKEND_STOCK_TRADING_INDEX_SEMANTICS_UNVERIFIED",
            "Weekend stock trading had begun, but this period's weekend index identity is not proven by the stored candle payload.",
        )
    return (
        "HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW",
        "Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied.",
    )


def next_observed_weekday(day: date, observed_dates):
    candidates = sorted(d for d in observed_dates if d > day and d.weekday() < 5)
    return candidates[0] if candidates else None


def weekday_gap_ranges(observed_dates, coverage_end=None):
    dates = sorted(set(observed_dates))
    if not dates:
        return []
    end_date = coverage_end or dates[-1]
    if end_date <= dates[0]:
        return []
    present = set(dates)
    missing = []
    cursor = dates[0] + timedelta(days=1)
    while cursor <= end_date:
        if cursor.weekday() < 5 and cursor not in present:
            missing.append(cursor)
        cursor += timedelta(days=1)
    ranges = []
    for day in missing:
        if ranges and day == ranges[-1][1] + timedelta(days=1):
            ranges[-1] = (ranges[-1][0], day)
        else:
            ranges.append((day, day))
    return ranges


def load_rows(conn, instrument_id):
    return conn.execute(
        """SELECT instrument_id, candle_time, candle_end, open, high, low, close,
                  volume, is_partial, source_payload
           FROM candles
           WHERE instrument_id=? AND timeframe='1d'
           ORDER BY candle_time""",
        (instrument_id,),
    ).fetchall()


def diagnose(db_path: Path, coverage_end=None) -> str:
    coverage_end = coverage_end or (date.today() - timedelta(days=1))
    conn = open_readonly(db_path)
    try:
        rows_by_id = {instrument_id: load_rows(conn, instrument_id) for instrument_id in MOEX_INSTRUMENTS}
        dates_by_id = {
            instrument_id: {d for row in rows if (d := parse_date(row["candle_time"])) is not None}
            for instrument_id, rows in rows_by_id.items()
        }
        weekend_rows = []
        partial_rows = []
        for instrument_id, rows in rows_by_id.items():
            for row in rows:
                day = parse_date(row["candle_time"])
                if row["is_partial"]:
                    partial_rows.append(row)
                if day is None or day.weekday() < 5:
                    continue
                regime, interpretation = classify_weekend_row(instrument_id, day)
                mapped = (
                    day
                    if day == date(2025, 11, 1)
                    else next_observed_weekday(day, dates_by_id["IMOEX"])
                    if instrument_id == "IMOEX" and day >= ALL_SESSION_INDEX_START
                    else None
                )
                weekend_rows.append({
                    "instrument_id": instrument_id,
                    "row": row,
                    "day": day,
                    "regime": regime,
                    "interpretation": interpretation,
                    "mapped": mapped,
                })

        out = [
            "# MOEX Session and Calendar Diagnostics",
            "",
            f"- Generated UTC: {datetime.utcnow().isoformat(timespec='seconds')}Z",
            f"- Candidate-gap coverage checked through: {coverage_end.isoformat()}",
            f"- Database: {db_path}",
            "- Read-only: true",
            "- Scope: five MOEX instruments; weekend-labelled rows, session-regime classification, candidate next-date mapping and weekday-gap inventory.",
            "- Raw SQLite candles and source payloads are not modified.",
            "",
            "## Executive summary",
            "",
        ]
        summary = []
        for instrument_id in MOEX_INSTRUMENTS:
            rows = rows_by_id[instrument_id]
            weekends = [item for item in weekend_rows if item["instrument_id"] == instrument_id]
            partials = [row for row in rows if row["is_partial"]]
            dates = sorted(dates_by_id[instrument_id])
            gaps = weekday_gap_ranges(dates, coverage_end)
            summary.append([
                instrument_id,
                len(rows),
                dates[0].isoformat() if dates else "n/a",
                dates[-1].isoformat() if dates else "n/a",
                len(weekends),
                len(partials),
                len(gaps),
            ])
        out += table(
            ["Instrument", "Rows", "First date", "Last date", "Weekend labels", "Partial rows", "Weekday-gap ranges"],
            summary,
        )
        out += [
            "",
            "Counts are descriptive. Candidate weekday gaps include dates after the last stored candle through the coverage-end date. They are not confirmed missing sessions until checked against the instrument-specific official calendar and source coverage.",
            "",
            "## Session regime rules used for IMOEX weekend labels",
            "",
            "| Date range | Diagnostic classification | Treatment for first-cycle processing |",
            "| --- | --- | --- |",
            "| Before 2025-03-01 | Historical special/shifted day or label artifact | Manual review; do not infer a standard weekend close. |",
            "| 2025-03-01 to 2025-06-27 | Weekend stock trading existed; index semantics unresolved | Quarantine weekend IMOEX rows pending source/session identity. |",
            "| 2025-06-28 to 2026-09-25 | IMOEX2 additional-session regime | Quarantine ordinary weekend additional-session observations from official IMOEX close. |",
            "| 2025-11-01 | Official working Saturday | Treat as regular main-session IMOEX; not IMOEX2 or a weekend additional session. |",
            "| From 2026-09-26 | All-session index calculation regime | Preserve event date; candidate mapping to first following observed weekday IMOEX row. |",
            "",
            "The dates above encode the already documented MOEX regime decisions. This script does not fetch or certify an official exchange calendar.",
            "",
            "## Weekend-labelled observations",
            "",
            "Every Saturday/Sunday-labelled row from CNYRUB_TOM, IMOEX, RGBI, CNYRUBF and IMOEXF is listed. Official working Saturdays are distinguished from additional weekend sessions. Source payload identity fields are surfaced when present.",
            "",
        ]
        for instrument_id in MOEX_INSTRUMENTS:
            selected = [item for item in weekend_rows if item["instrument_id"] == instrument_id]
            out.append(f"### {instrument_id}: {len(selected)} rows")
            if not selected:
                out += ["No weekend-labelled rows.", ""]
                continue
            rendered = []
            for item in selected:
                row = item["row"]
                mapped = item["mapped"].isoformat() if item["mapped"] else "UNRESOLVED"
                rendered.append([
                    item["day"].isoformat(),
                    item["day"].strftime("%A"),
                    row["candle_end"] or "NULL",
                    row["open"], row["high"], row["low"], row["close"],
                    item["regime"],
                    item["interpretation"],
                    mapped,
                    payload_identity(row["source_payload"]),
                    row["source_payload"] or "(empty)",
                ])
            out += table(
                ["Event date", "Weekday", "Candle end", "Open", "High", "Low", "Close",
                 "Regime", "Interpretation", "Candidate research date", "Payload identity", "Full source payload"],
                rendered,
            )
            out.append("")

        out += [
            "## Partial MOEX proxy rows",
            "",
            "These rows carry the stored is_partial=1 ingestion flag. The downloader sets it using candle_time date versus the download date; this diagnostic does not recompute it. The flag can become stale, and weekend-session rows may be assigned to the next trading date. Check candle_end and refresh status before interpreting the flag as current incompleteness.",
            "",
        ]
        if partial_rows:
            out += table(
                ["Instrument", "Timestamp", "Candle end", "Open", "High", "Low", "Close", "Source payload"],
                [[row["instrument_id"], row["candle_time"], row["candle_end"] or "NULL",
                  row["open"], row["high"], row["low"], row["close"], row["source_payload"] or "(empty)"]
                 for row in partial_rows],
            )
        else:
            out.append("No partial rows in the selected MOEX instruments.")
        out.append("")

        out += ["## Candidate missing weekday ranges", ""]
        for instrument_id in MOEX_INSTRUMENTS:
            ranges = weekday_gap_ranges(dates_by_id[instrument_id], coverage_end)
            out.append(f"### {instrument_id}: {len(ranges)} ranges")
            if ranges:
                out += table(
                    ["From", "To", "Candidate weekdays"],
                    [[start.isoformat(), end.isoformat(),
                      sum(1 for n in range((end - start).days + 1)
                          if (start + timedelta(days=n)).weekday() < 5)]
                     for start, end in ranges],
                )
            else:
                out.append("No candidate weekday gaps through the coverage-end date.")
            out.append("")

        out += [
            "## Interpretation boundaries",
            "",
            "- Weekend labels before the modern weekend-trading regimes are not automatically errors; they may reflect historical special/shifted working days or date-label conventions.",
            "- From 2025-06-28 through 2026-09-25, weekend IMOEX-labelled rows are quarantined from the official IMOEX close series because additional-session index calculation used IMOEX2.",
            "- 2025-11-01 was an official working Saturday: MOEX announced normal trading on all markets, and the IMOEX close 2532.66 matches the Bank of Russia daily index table. It is a regular official IMOEX observation, not an IMOEX2 additional-session value.",
            "- From 2026-09-26, weekend index values are event observations. The candidate research date shown is the next observed weekday IMOEX row, not a calendar-certified first working day. Preserve both dates and confirm against the official session calendar before processing.",
            "- For CNYRUB_TOM, RGBI, CNYRUBF and IMOEXF, the IMOEX index regime must not be blindly applied. Their weekend rows remain individually classified as requiring instrument-specific session confirmation.",
            "- The script does not infer special weekday sessions, certify holidays, or turn absent weekdays into confirmed missing sessions.",
            "- No row is deleted, corrected, forward-filled, resampled, relabelled in SQLite or synthesized.",
            "",
            "## Audit decision",
            "",
            "This report is evidence for manual session classification. It is not a clean calendar or a final processing mask. Unresolved rows must remain quarantined or explicitly accepted before the data-quality audit can close.",
            "",
        ]
        return "\n".join(out)
    finally:
        conn.close()


def main():
    args = parse_args()
    db_path = Path(args.db_path)
    if not db_path.is_absolute():
        db_path = PROJECT_ROOT / db_path
    if not db_path.exists():
        raise SystemExit(f"Database not found: {db_path}")
    output = Path(args.output)
    if not output.is_absolute():
        output = PROJECT_ROOT / output
    output.parent.mkdir(parents=True, exist_ok=True)
    coverage_end = parse_date(args.coverage_end) if args.coverage_end else (date.today() - timedelta(days=1))
    if coverage_end is None:
        raise SystemExit("--coverage-end must use YYYY-MM-DD")
    report = diagnose(db_path, coverage_end=coverage_end)
    output.write_text(report + "\n", encoding="utf-8")
    print("MOEX SESSION DIAGNOSTICS COMPLETE")
    print(f"Report: {output}")
    print("SQLite opened read-only; raw candles and source payloads unchanged.")


if __name__ == "__main__":
    main()
