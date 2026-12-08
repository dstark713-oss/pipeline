from __future__ import annotations

import argparse
import json
import math
import sqlite3
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from downloader import DB_PATH, PROJECT_ROOT

PRICE_SERIES = ("IMOEX", "RGBI", "BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO")
COMMODITY_SERIES = ("BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO")
RATE_AND_VOL_NULL_SERIES = ("US10Y", "US5Y", "US13W", "VIX")
NULL_SERIES = (*COMMODITY_SERIES, "DXY", *RATE_AND_VOL_NULL_SERIES)
MOEX_WEEKEND_SERIES = ("CNYRUB_TOM", "IMOEX", "RGBI", "CNYRUBF", "IMOEXF")
CRYPTO = ("BTCUSDT_SPOT", "ETHUSDT_SPOT")
MARKETS = ("SP500_INDEX", "NASDAQ100_INDEX", "IMOEX")
GAP_SERIES = (*COMMODITY_SERIES, "DXY")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Read-only detailed data diagnostics; writes a human-readable report into docs/research/global_macro_trading/reports."
    )
    parser.add_argument("--db-path", default=str(DB_PATH))
    parser.add_argument(
        "--output",
        default="docs/research/global_macro_trading/reports/data_quality_diagnostics.md",
        help="Markdown report path; defaults to the research reports directory.",
    )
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


def weekday_name(value):
    day = date_of(value)
    return ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")[day.weekday()] if day else "unknown"


def rows_for(conn, instrument_id, predicate="1=1", params=()):
    return conn.execute(
        f"""SELECT instrument_id, candle_time, candle_end, open, high, low, close,
                   volume, is_partial, source_payload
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


def bound_flags(row):
    o, h, l, c = (row[k] for k in ("open", "high", "low", "close"))
    if any(v is None for v in (o, h, l, c)):
        return []
    flags = []
    if h < o:
        flags.append("HIGH_BELOW_OPEN")
    if h < c:
        flags.append("HIGH_BELOW_CLOSE")
    if h < l:
        flags.append("HIGH_BELOW_LOW")
    if l > o:
        flags.append("LOW_ABOVE_OPEN")
    if l > c:
        flags.append("LOW_ABOVE_CLOSE")
    if l > h:
        flags.append("LOW_ABOVE_HIGH")
    return flags


def max_bound_breach(row):
    o, h, l, c = (row[k] for k in ("open", "high", "low", "close"))
    if any(v is None for v in (o, h, l, c)):
        return None
    return max(0.0, o - h, c - h, l - h, l - o, l - c)


def fmt(value):
    if value is None:
        return "NULL"
    if isinstance(value, float):
        return f"{value:.10g}"
    return str(value)


def safe_cell(value):
    return str(value).replace("|", r"\|").replace("\n", " ").replace("\r", " ")


def payload_cell(row):
    payload = row["source_payload"]
    if not payload:
        return "(empty)"
    return "PAYLOAD: " + safe_cell(payload)


def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |",
             "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(safe_cell(x) for x in row) + " |")
    return lines


def weekday_gaps(rows):
    dates = sorted({date_of(r["candle_time"]) for r in rows if date_of(r["candle_time"])})
    if len(dates) < 2:
        return []
    present = set(dates)
    missing = []
    cursor = dates[0] + timedelta(days=1)
    while cursor < dates[-1]:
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


def payload_signature(row):
    return row["source_payload"] or "(empty source_payload)"


def _linear_quantile(values, fraction):
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def commodity_close_discontinuities(rows, threshold=8.0):
    """Find robust close-return outliers without bridging null or OHLC-invalid rows."""
    values = []
    for previous, current in zip(rows, rows[1:]):
        if bad_bounds(previous) or bad_bounds(current):
            continue
        p0, p1 = previous["close"], current["close"]
        d0, d1 = date_of(previous["candle_time"]), date_of(current["candle_time"])
        if p0 is None or p1 is None or p0 <= 0 or p1 <= 0 or d0 is None or d1 is None:
            continue
        elapsed = max((d1 - d0).days, 1)
        log_return = math.log(p1 / p0)
        values.append({
            "previous_timestamp": previous["candle_time"],
            "candle_time": current["candle_time"],
            "previous_close": p0,
            "close": p1,
            "elapsed_days": elapsed,
            "scaled_return": log_return / math.sqrt(elapsed),
            "log_return": log_return,
        })
    if len(values) < 100:
        return []
    scaled = [item["scaled_return"] for item in values]
    center = statistics.median(scaled)
    mad = statistics.median(abs(value - center) for value in scaled)
    if mad > 1e-12:
        robust_scale = mad / 0.67448975
        scale_method = "MAD"
    else:
        iqr = _linear_quantile(scaled, 0.75) - _linear_quantile(scaled, 0.25)
        if iqr <= 1e-12:
            return []
        robust_scale = iqr / 1.3489795
        scale_method = "IQR_FALLBACK"
    candidates = []
    for item in values:
        robust_z = (item["scaled_return"] - center) / robust_scale
        if abs(robust_z) >= threshold:
            candidates.append({
                "previous_timestamp": item["previous_timestamp"],
                "candle_time": item["candle_time"],
                "previous_close": item["previous_close"],
                "close": item["close"],
                "elapsed_days": item["elapsed_days"],
                "close_log_return_pct": (math.exp(item["log_return"]) - 1.0) * 100.0,
                "robust_z": robust_z,
                "scale_method": scale_method,
            })
    return sorted(candidates, key=lambda item: abs(item["robust_z"]), reverse=True)

def diagnose(db_path: Path) -> str:
    conn = open_readonly(db_path)
    try:
        out = [
            "# Global Macro Dataset: Detailed Data-Quality Diagnostics", "",
            f"- Generated UTC: {datetime.now(timezone.utc).isoformat()}",
            f"- Database: {db_path}",
            "- Read-only: true",
            "- Scope: full source payloads for flagged rows, calendar-gap candidates and grouped anomaly classifications.",
            "- Raw SQLite candles are not modified.", "",
            "## Executive inventory", "",
        ]

        bounds_by_id = {
            instrument_id: [r for r in rows_for(conn, instrument_id) if bad_bounds(r)]
            for instrument_id in PRICE_SERIES
        }
        inventory = []
        for instrument_id in (*NULL_SERIES, *MOEX_WEEKEND_SERIES):
            all_rows = rows_for(conn, instrument_id)
            nulls = [r for r in all_rows if any(r[k] is None for k in ("open", "high", "low", "close"))]
            weekends = [r for r in all_rows if date_of(r["candle_time"]) and date_of(r["candle_time"]).weekday() >= 5]
            partials = [r for r in all_rows if r["is_partial"]]
            inventory.append([instrument_id, len(bounds_by_id.get(instrument_id, [])), len(nulls), len(weekends), len(partials)])
        out += table(["Instrument", "OHLC-bound violations", "NULL OHLC", "Weekend labels", "Partial rows"], inventory)
        out += [
            "",
            "Counts are diagnostics, not deletion instructions. Full source payloads below are retained as returned by the source adapter.",
            "Weekday-gap candidates are generated from Monday-Friday calendar dates only. Without authoritative exchange calendars, holidays and special closures remain possible explanations.",
            "",
            "## 1. OHLC-bound violations: grouped by violated constraint", "",
            "A valid candle normally satisfies High >= max(Open, Close, Low) and Low <= min(Open, Close, High). Each row is assigned every violated constraint. The complete original source_payload is included for classification.",
            "",
        ]
        for instrument_id in PRICE_SERIES:
            candidates = bounds_by_id[instrument_id]
            out.append(f"### {instrument_id}: {len(candidates)} rows")
            if not candidates:
                out += ["No rows.", ""]
                continue
            counts = Counter(flag for r in candidates for flag in bound_flags(r))
            out += table(["Violation type", "Rows"], sorted(counts.items()))
            out.append("")
            grouped = defaultdict(list)
            for row in candidates:
                grouped[tuple(bound_flags(row))].append(row)
            for flags, rows in sorted(grouped.items(), key=lambda item: (-len(item[1]), item[0])):
                out.append(f"#### {' + '.join(flags)}: {len(rows)} rows")
                out += table(
                    ["Timestamp", "Candle end", "Open", "High", "Low", "Close", "Max breach", "Source payload"],
                    [[r["candle_time"], r["candle_end"] or "NULL",
                      *(fmt(r[k]) for k in ("open", "high", "low", "close")),
                      fmt(max_bound_breach(r)), payload_cell(r)] for r in rows],
                )
                out.append("")

        out += [
            "## 2. Commodity-futures NULL OHLC rows", "",
            "All rows with at least one NULL OHLC field are listed, including weekday and weekend labels. Payloads distinguish genuine empty sessions from provider-generated missing records.",
            "",
        ]
        for instrument_id in COMMODITY_SERIES:
            candidates = [r for r in rows_for(conn, instrument_id)
                          if any(r[k] is None for k in ("open", "high", "low", "close"))]
            out.append(f"### {instrument_id}: {len(candidates)} rows")
            if candidates:
                out += table(
                    ["Timestamp", "Candle end", "Open", "High", "Low", "Close", "Weekday", "Source payload"],
                    [[r["candle_time"], r["candle_end"] or "NULL",
                      *(fmt(r[k]) for k in ("open", "high", "low", "close")),
                      weekday_name(r["candle_time"]),
                      payload_cell(r)] for r in candidates],
                )
            else:
                out.append("No NULL OHLC rows.")
            out.append("")

        out += [
            "## 3. Commodity continuous-series close discontinuities", "",
            "Robust close-to-close return candidates use the same 8-sigma MAD/IQR fallback convention as the first-pass audit. Pairs touching NULL or OHLC-bound-invalid rows are skipped, so a return is never bridged across an excluded close. These are large-move review candidates, not proof of a futures roll; Yahoo continuous-series data do not expose the underlying contract transition here.", "",
        ]
        for instrument_id in COMMODITY_SERIES:
            candidates = commodity_close_discontinuities(rows_for(conn, instrument_id))
            out.append(f"### {instrument_id}: {len(candidates)} candidates")
            if candidates:
                out += table(
                    ["Previous timestamp", "Timestamp", "Previous close", "Close",
                     "Elapsed calendar days", "Close return %", "Robust z", "Scale"],
                    [[item["previous_timestamp"], item["candle_time"],
                      fmt(item["previous_close"]), fmt(item["close"]),
                      item["elapsed_days"], fmt(item["close_log_return_pct"]),
                      fmt(item["robust_z"]), item["scale_method"]]
                     for item in candidates],
                )
            else:
                out.append("No candidates at the configured threshold or insufficient valid adjacent observations.")
            out.append("")

        out += [
            "## 4. DXY NULL OHLC: payload signatures and exceptional dates", ""
            "DXY has many Sunday rows. To avoid repeating an identical empty payload thousands of times, rows are grouped by weekday and exact source_payload signature. Every non-Sunday NULL row is listed individually; Sunday groups show count, date range and boundary examples.",
            "",
        ]
        dxy_nulls = [r for r in rows_for(conn, "DXY")
                     if any(r[k] is None for k in ("open", "high", "low", "close"))]
        grouped_dxy = defaultdict(list)
        for row in dxy_nulls:
            d = date_of(row["candle_time"])
            key = (weekday_name(row["candle_time"]), payload_signature(row))
            grouped_dxy[key].append(row)
        for (weekday, signature), rows in sorted(grouped_dxy.items(), key=lambda item: (-len(item[1]), item[0][0])):
            out.append(f"### {weekday}: {len(rows)} rows; payload signature")
            out.append("PAYLOAD SIGNATURE: " + safe_cell(signature))
            if weekday == "Sunday":
                examples = rows[:3] + (rows[-3:] if len(rows) > 3 else [])
                out += table(
                    ["Example timestamp", "Candle end", "Open", "High", "Low", "Close", "Source payload"],
                    [[r["candle_time"], r["candle_end"] or "NULL",
                      *(fmt(r[k]) for k in ("open", "high", "low", "close")), payload_cell(r)]
                     for r in examples],
                )
            else:
                out += table(
                    ["Timestamp", "Candle end", "Open", "High", "Low", "Close", "Source payload"],
                    [[r["candle_time"], r["candle_end"] or "NULL",
                      *(fmt(r[k]) for k in ("open", "high", "low", "close")), payload_cell(r)]
                     for r in rows],
                )
            out.append("")

        out += [
            "## 5. US yield-index and VIX NULL OHLC rows", "",
            "These rows were present in the first-pass audit but were not expanded in the previous detail report. They are grouped by instrument, weekday and exact source_payload signature. Every date is listed; empty rows are not forward-filled.",
            "",
        ]
        for instrument_id in RATE_AND_VOL_NULL_SERIES:
            candidates = [r for r in rows_for(conn, instrument_id)
                          if any(r[k] is None for k in ("open", "high", "low", "close"))]
            grouped = defaultdict(list)
            for row in candidates:
                grouped[(weekday_name(row["candle_time"]), payload_signature(row))].append(row)
            out.append(f"### {instrument_id}: {len(candidates)} NULL OHLC rows")
            if not candidates:
                out.append("No NULL OHLC rows.")
            for (weekday, signature), grouped_rows in sorted(
                grouped.items(), key=lambda item: (-len(item[1]), item[0][0])
            ):
                out.append(f"#### {weekday}: {len(grouped_rows)} rows")
                out.append("PAYLOAD SIGNATURE: " + safe_cell(signature))
                out += table(
                    ["Timestamp", "Candle end", "Open", "High", "Low", "Close", "Source payload"],
                    [[row["candle_time"], row["candle_end"] or "NULL",
                      *(fmt(row[k]) for k in ("open", "high", "low", "close")),
                      payload_cell(row)] for row in grouped_rows],
                )
                out.append("")

        out += [
            "## 6. Candidate missing weekday sessions", "",
            "These are absent Monday-Friday calendar dates between the first and last observed rows. They are NOT confirmed missing exchange sessions: holiday calendars, special sessions, source coverage and instrument-specific trading schedules have not yet been applied.",
            "",
        ]
        for instrument_id in GAP_SERIES:
            rows = rows_for(conn, instrument_id)
            ranges = weekday_gaps(rows)
            count = sum(
                sum(1 for n in range((end - start).days + 1)
                    if (start + timedelta(days=n)).weekday() < 5)
                for start, end in ranges
            )
            out.append(f"### {instrument_id}: {count} candidate weekday dates in {len(ranges)} ranges")
            if ranges:
                out += table(["From", "To", "Candidate weekdays"], [
                    [start.isoformat(), end.isoformat(),
                     sum(1 for n in range((end - start).days + 1)
                         if (start + timedelta(days=n)).weekday() < 5)]
                    for start, end in ranges
                ])
            else:
                out.append("No weekday gaps inside observed coverage.")
            out.append("")

        out += [
            "## 7. MOEX weekend observations with source payload", "",
            "All Saturday/Sunday labels are shown with begin timestamp, candle_end and complete source_payload. They are not assumed erroneous; classify by period and source semantics.",
            "",
        ]
        for instrument_id in MOEX_WEEKEND_SERIES:
            candidates = [r for r in rows_for(conn, instrument_id)
                          if date_of(r["candle_time"]) and date_of(r["candle_time"]).weekday() >= 5]
            out.append(f"### {instrument_id}: {len(candidates)} rows")
            if candidates:
                out += table(
                    ["Timestamp / begin", "Candle end", "Open", "High", "Low", "Close", "Source payload"],
                    [[r["candle_time"], r["candle_end"] or "NULL",
                      *(fmt(r[k]) for k in ("open", "high", "low", "close")), payload_cell(r)]
                     for r in candidates],
                )
            else:
                out.append("No weekend rows.")
            out.append("")

        out += [
            "## 8. US13W non-positive observations with source payload", "",
            "A negative yield level is not inherently invalid. The purpose here is to inspect the exact vendor records, especially any internally inconsistent OHLC candle.",
            "",
        ]
        irx = [r for r in rows_for(conn, "US13W")
               if any(r[k] is not None and r[k] <= 0 for k in ("open", "high", "low", "close"))]
        out.append(f"### US13W: {len(irx)} rows")
        if irx:
            out += table(
                ["Timestamp", "Candle end", "Open", "High", "Low", "Close", "Source payload"],
                [[r["candle_time"], r["candle_end"] or "NULL",
                  *(fmt(r[k]) for k in ("open", "high", "low", "close")), payload_cell(r)]
                 for r in irx],
            )
        else:
            out.append("No non-positive OHLC observations.")
        out.append("")

        out += ["## 9. Partial MOEX proxy rows with source payload", ""]
        partials = []
        for instrument_id in ("CNYRUBF", "IMOEXF"):
            partials.extend(r for r in rows_for(conn, instrument_id) if r["is_partial"])
        if partials:
            out += table(
                ["Instrument", "Timestamp / begin", "Candle end", "Open", "High", "Low", "Close", "Source payload"],
                [[r["instrument_id"], r["candle_time"], r["candle_end"] or "NULL",
                  *(fmt(r[k]) for k in ("open", "high", "low", "close")), payload_cell(r)]
                 for r in partials],
            )
        else:
            out.append("No partial rows in selected MOEX proxy series.")
        out.append("")

        out += [
            "## 10. Corrected crypto weekend coverage", "",
            "Denominator includes only target-market Mondays on or after the first crypto observation plus two calendar days. This checks Saturday and Sunday date presence only; it is not a test of exact close-time availability.",
            "",
        ]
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
                coverage.append([crypto_id, market_id, first_crypto or "n/a", len(eligible), len(covered),
                                 f"{ratio:.1%}" if ratio is not None else "n/a"])
        out += table(["Crypto", "Market", "Crypto start", "Eligible Mondays", "Sat+Sun present", "Coverage"], coverage)
        out += [
            "", "## Interpretation boundaries", "",
            "- Daily close-time mismatch is an explicitly accepted first-cycle approximation to preserve historical depth. Do not treat it as an audit blocker or silently demand intraday data. Preserve timestamps and disclose the assumption; a later timing-lag correction/sensitivity analysis is required.",
            "- Multiple-testing correction controls statistical false discoveries. Slippage/transaction-cost modeling is a separate economic correction. If measured execution data are unavailable, build transparent scenario-based assumptions rather than claiming a fixed cost is observed.",
            "- Treasury yield indices (^TNX, ^FVX, ^IRX) are levels, not ordinary asset-price returns. Use changes in percentage points/basis points for first differences.",
            "- A negative yield level is not automatically invalid. Validate source conventions and internal OHLC consistency.",
            "- Yahoo continuous futures may contain vendor artifacts and roll seams. Preserve raw history; never repair raw rows in place.",
            "- Weekday gaps are candidates only until exchange calendars and instrument-specific sessions are applied.",
            "- No source candle is deleted, corrected, forward-filled or synthesized by this diagnostic.",
            "", "## Audit boundary", "",
            "This report supplies concrete source records and calendar candidates. It does not certify exchange calendars or prove exact intraday availability. The user's accepted first-cycle daily-bar approximation remains in force.",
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
    report = diagnose(db_path)
    output.write_text(report + "\n", encoding="utf-8")
    print("DETAILED DATA-QUALITY DIAGNOSTICS COMPLETE")
    print(f"Report: {output}")
    print("Format: Markdown in docs/research/global_macro_trading/reports; SQLite opened read-only; source data unchanged.")


if __name__ == "__main__":
    main()
