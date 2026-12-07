from __future__ import annotations

import argparse
import json
import sqlite3
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from downloader import DB_PATH, PROJECT_ROOT

PRICE_SERIES = (
    "IMOEX", "RGBI", "BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO"
)
NULL_SERIES = ("BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO", "DXY")
MOEX_WEEKEND_SERIES = ("CNYRUB_TOM", "IMOEX", "RGBI", "CNYRUBF", "IMOEXF")
CRYPTO = ("BTCUSDT_SPOT", "ETHUSDT_SPOT")
MARKETS = ("SP500_INDEX", "NASDAQ100_INDEX", "IMOEX")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Read-only second-pass diagnostics; writes a human-readable Markdown report only."
    )
    parser.add_argument("--db-path", default=str(DB_PATH))
    parser.add_argument("--output", default=None, help="Markdown output path; defaults beside SQLite.")
    return parser.parse_args()


def open_readonly(path: Path):
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def date_of(value):
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).date()
    except (TypeError, ValueError):
        return None


def rows_for(conn, instrument_id, predicate="1=1", params=()):
    return conn.execute(
        f"""SELECT instrument_id, candle_time, open, high, low, close, volume,
                   is_partial, source_payload
            FROM candles
            WHERE instrument_id=? AND timeframe='1d' AND ({predicate})
            ORDER BY candle_time""",
        (instrument_id, *params),
    ).fetchall()


def bad_bounds(row):
    values = [row[k] for k in ("open", "high", "low", "close")]
    if any(v is None for v in values):
        return False
    o, h, l, c = values
    return h < max(o, c, l) or l > min(o, c, h)


def fmt(value):
    if value is None:
        return "NULL"
    if isinstance(value, float):
        return f"{value:.8g}"
    return str(value)


def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |",
             "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(x).replace("|", "\\|").replace("\n", " ") for x in row) + " |")
    return lines


def diagnose(db_path: Path) -> str:
    conn = open_readonly(db_path)
    try:
        out = [
            "# Global Macro Dataset: Focused Diagnostics", "",
            f"- Generated UTC: {datetime.now(timezone.utc).isoformat()}",
            f"- Database: {db_path}",
            "- Read-only: true",
            "- Scope: concrete anomaly rows and corrected calendar diagnostics",
            "- No source candles are modified.", "",
        ]

        out += ["## OHLC bound violations", "",
                "Rows below violate high/low containment. These are concrete candidates, not automatic deletion instructions.", ""]
        for instrument_id in PRICE_SERIES:
            candidates = [r for r in rows_for(conn, instrument_id) if bad_bounds(r)]
            out.append(f"### {instrument_id}: {len(candidates)} rows")
            if candidates:
                out += table(
                    ["Timestamp", "Open", "High", "Low", "Close"],
                    [[r["candle_time"], *(fmt(r[k]) for k in ("open", "high", "low", "close"))]
                     for r in candidates],
                )
            else:
                out.append("No rows.")
            out.append("")

        out += ["## NULL OHLC rows", "",
                "NULL values are listed separately from invalid bounds. A missing OHLC component must not be interpreted as a zero price.", ""]
        for instrument_id in NULL_SERIES:
            candidates = [r for r in rows_for(conn, instrument_id)
                          if any(r[k] is None for k in ("open", "high", "low", "close"))]
            out.append(f"### {instrument_id}: {len(candidates)} rows")
            if candidates:
                out += table(
                    ["Timestamp", "Open", "High", "Low", "Close", "Payload"],
                    [[r["candle_time"], *(fmt(r[k]) for k in ("open", "high", "low", "close")),
                      (r["source_payload"] or "")[:180]] for r in candidates],
                )
            else:
                out.append("No rows.")
            out.append("")

        out += ["## US13W zero and negative values", "",
                "The ^IRX series is a quoted yield index, not an ordinary asset price. Values are shown without classifying negative levels as invalid by price logic.", ""]
        irx = [r for r in rows_for(conn, "US13W")
               if any(r[k] is not None and r[k] <= 0 for k in ("open", "high", "low", "close"))]
        out.append(f"### US13W: {len(irx)} rows")
        if irx:
            out += table(["Timestamp", "Open", "High", "Low", "Close"],
                         [[r["candle_time"], *(fmt(r[k]) for k in ("open", "high", "low", "close"))]
                          for r in irx])
        else:
            out.append("No zero/negative OHLC values.")
        out.append("")

        out += ["## Partial rows", ""]
        partials = []
        for instrument_id in ("CNYRUBF", "IMOEXF"):
            partials.extend(r for r in rows_for(conn, instrument_id) if r["is_partial"])
        if partials:
            out += table(["Instrument", "Timestamp", "Open", "High", "Low", "Close"],
                         [[r["instrument_id"], r["candle_time"],
                           *(fmt(r[k]) for k in ("open", "high", "low", "close"))] for r in partials])
        else:
            out.append("No partial rows in the selected MOEX proxy series.")
        out.append("")

        out += ["## Weekend observations: MOEX and DXY", "",
                "Dates and OHLC are shown for classification. Weekend timestamps are not deleted or assumed erroneous.", ""]
        for instrument_id in (*MOEX_WEEKEND_SERIES, "DXY"):
            candidates = [r for r in rows_for(conn, instrument_id)
                          if (date_of(r["candle_time"]) and date_of(r["candle_time"]).weekday() >= 5)]
            out.append(f"### {instrument_id}: {len(candidates)} rows")
            if candidates:
                out += table(["Timestamp", "Open", "High", "Low", "Close"],
                             [[r["candle_time"], *(fmt(r[k]) for k in ("open", "high", "low", "close"))]
                              for r in candidates])
            else:
                out.append("No weekend rows.")
            out.append("")

        out += ["## Corrected crypto weekend coverage", "",
                "Denominator includes only target-market Mondays on or after the first crypto observation plus two calendar days. This removes Mondays before the crypto series existed. The test checks Saturday and Sunday date presence only; it does not prove that the Sunday candle was complete and available before a Monday decision.", ""]
        coverage = []
        for crypto_id in CRYPTO:
            crypto_dates = {date_of(r["candle_time"]) for r in rows_for(conn, crypto_id)}
            crypto_dates.discard(None)
            first_crypto = min(crypto_dates) if crypto_dates else None
            for market_id in MARKETS:
                market_dates = {date_of(r["candle_time"]) for r in rows_for(conn, market_id)}
                market_dates.discard(None)
                eligible = sorted(d for d in market_dates
                                  if d.weekday() == 0 and first_crypto and d >= first_crypto + timedelta(days=2))
                covered = [d for d in eligible
                           if d - timedelta(days=1) in crypto_dates and d - timedelta(days=2) in crypto_dates]
                ratio = len(covered) / len(eligible) if eligible else None
                coverage.append([
                    crypto_id, market_id, first_crypto or "n/a", len(eligible), len(covered),
                    f"{ratio:.1%}" if ratio is not None else "n/a",
                ])
        out += table(["Crypto", "Market", "Crypto start", "Eligible Mondays", "Sat+Sun present", "Coverage"],
                     coverage)
        out += ["", "## Interpretation rules", "",
                "- Treasury yield indices (^TNX, ^FVX, ^IRX) are levels, not tradable price series. Use absolute changes in percentage points or basis points, not percentage returns, for their first-difference features.",
                "- A negative yield level is not inherently an invalid price; validate against the instrument's quote convention and source history.",
                "- OHLC bound violations require source-payload inspection before exclusion. Never repair raw rows in place.",
                "- Yahoo continuous futures may contain vendor artifacts and roll seams. Preserve raw history; later processing may exclude/adjust only with documented evidence.",
                "- DXY weekend labels and NULL rows must be classified from their actual payload and source semantics; do not infer valid sessions from calendar weekday alone.",
                "- Daily candle labels are not exact availability timestamps. Conservative lag remains necessary for point-in-time joins.",
                "", "## Audit boundary", "",
                "This diagnostic does not certify exchange calendars, verify source pages, or prove exact intraday availability. It supplies concrete records for the next classification decision.", ""]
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
    output = Path(args.output) if args.output else db_path.parent / "audit_details.md"
    if not output.is_absolute():
        output = PROJECT_ROOT / output
    output.parent.mkdir(parents=True, exist_ok=True)
    report = diagnose(db_path)
    output.write_text(report + "\n", encoding="utf-8")
    print("FOCUSED DIAGNOSTICS COMPLETE")
    print(f"Report: {output}")
    print("Format: Markdown only; SQLite opened read-only; source data unchanged.")


if __name__ == "__main__":
    main()
