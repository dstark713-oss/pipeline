from __future__ import annotations

import argparse
import json
import math
import sqlite3
import statistics
from datetime import datetime, timedelta, timezone
from pathlib import Path

from downloader import ALL_INSTRUMENTS, DB_PATH, PROJECT_ROOT

EXPECTED = {item.instrument_id: item for item in ALL_INSTRUMENTS}
REQUIRED = {
    "instruments": {"instrument_id", "source", "source_symbol", "series_role", "has_volume"},
    "candles": {"instrument_id", "timeframe", "candle_time", "open", "high", "low", "close",
                "volume", "turnover", "is_partial", "source_payload"},
    "download_runs": {"run_id", "instrument_id", "status", "rows_received", "first_candle", "last_candle"},
}
CRYPTO = {"BTCUSDT_SPOT", "ETHUSDT_SPOT"}


def parse_args():
    parser = argparse.ArgumentParser(description="Read-only audit of the global macro SQLite dataset.")
    parser.add_argument("--db-path", default=str(DB_PATH))
    parser.add_argument("--output-dir", default=None)
    return parser.parse_args()


def parse_date(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except (TypeError, ValueError):
        return None


def gaps(dates, include_weekends=False):
    ordered = sorted(set(dates))
    missing = []
    for left, right in zip(ordered, ordered[1:]):
        current = left + timedelta(days=1)
        while current < right:
            if include_weekends or current.weekday() < 5:
                missing.append(current.isoformat())
            current += timedelta(days=1)
    return missing


def open_readonly(path):
    uri = path.resolve().as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def _linear_quantile(values, fraction):
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def close_return_outliers(rows, threshold=8.0):
    values = []
    for previous, current in zip(rows, rows[1:]):
        p0, p1 = previous["close"], current["close"]
        d0, d1 = parse_date(previous["candle_time"]), parse_date(current["candle_time"])
        if p0 is None or p1 is None or p0 <= 0 or p1 <= 0 or d0 is None or d1 is None:
            continue
        elapsed = max((d1 - d0).days, 1)
        log_return = math.log(p1 / p0)
        values.append((current["candle_time"], log_return / math.sqrt(elapsed), log_return))
    if len(values) < 100:
        return []

    scaled = [v[1] for v in values]
    center = statistics.median(scaled)
    mad = statistics.median(abs(x - center) for x in scaled)

    # MAD can be exactly zero for discrete or symmetric samples when the
    # median lands on one of two repeated modes (e.g. alternating +/- returns).
    # Fall back to the interquartile range rather than silently suppressing
    # every outlier in an otherwise variable series.
    if mad > 1e-12:
        robust_scale = mad / 0.67448975
        scale_method = "MAD"
    else:
        q1 = _linear_quantile(scaled, 0.25)
        q3 = _linear_quantile(scaled, 0.75)
        iqr = q3 - q1
        if iqr <= 1e-12:
            return []
        robust_scale = iqr / 1.3489795
        scale_method = "IQR_FALLBACK"

    candidates = []
    for stamp, value, raw_return in values:
        robust_z = (value - center) / robust_scale
        if abs(robust_z) >= threshold:
            candidates.append({
                "candle_time": stamp,
                "close_log_return_pct": (math.exp(raw_return) - 1.0) * 100.0,
                "robust_z": robust_z,
                "scale_method": scale_method,
            })
    return sorted(candidates, key=lambda x: abs(x["robust_z"]), reverse=True)


def audit_database(db_path):
    report = {
        "audit_version": 1,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "database": str(db_path),
        "read_only": True,
        "overall_status": "PASS",
        "structural_checks": {},
        "instruments": [],
        "cross_series": {},
        "temporal_model": {
            "different_daily_close_times_accepted": True,
            "same_date_close_synchronization_required": False,
            "yahoo_timestamp_limitation": (
                "The downloader converts timezone-aware Yahoo bar labels to UTC before storage; original "
                "exchange timezone/session-close metadata is not stored in a dedicated field."
            ),
            "moex_timestamp_limitation": (
                "MOEX candle begin/end timestamps are retained as returned by ISS; their timezone/session "
                "semantics must be confirmed before exact cross-market synchronization."
            ),
            "processing_contract": [
                "Preserve raw BTC and ETH Saturday/Sunday candles.",
                "Build decision rows on the calendar of the market being evaluated or traded.",
                "For a Monday decision, weekend crypto movement may be represented as the cumulative return "
                "from Friday close to the latest fully completed weekend candle available before the decision.",
                "Use explicit point-in-time availability cutoffs; calendar date alone does not prove a close was known.",
                "Do not synthesize closed-market candles or zero returns.",
                "Daily OHLC cannot reconstruct exact intraday synchronization; use a conservative lag or intraday data "
                "if exact market-open prices are required."
            ],
            "calendar_gap_caveat": (
                "Missing weekdays are candidates for review, not confirmed missing sessions. Exchange holidays, "
                "special sessions and vendor omissions require calendar/source confirmation."
            ),
        },
        "issues": [],
    }
    if not db_path.exists():
        report["overall_status"] = "BLOCKED"
        report["issues"].append({"severity": "BLOCKER", "code": "DATABASE_NOT_FOUND"})
        return report

    try:
        conn = open_readonly(db_path)
    except sqlite3.Error as exc:
        report["overall_status"] = "BLOCKED"
        report["issues"].append({"severity": "BLOCKER", "code": "DATABASE_OPEN_FAILED", "detail": str(exc)})
        return report

    try:
        tables = {r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        missing_tables = sorted(set(REQUIRED) - tables)
        missing_columns = {}
        for table in set(REQUIRED) & tables:
            actual = {r["name"] for r in conn.execute("PRAGMA table_info(" + table + ")")}
            absent = sorted(REQUIRED[table] - actual)
            if absent:
                missing_columns[table] = absent
        report["structural_checks"] = {
            "database_exists": True,
            "opened_read_only": True,
            "tables": sorted(tables),
            "missing_tables": missing_tables,
            "missing_columns": missing_columns,
            "duplicate_candle_keys": None,
        }
        if missing_tables or missing_columns:
            report["overall_status"] = "BLOCKED"
            report["issues"].append({"severity": "BLOCKER", "code": "SCHEMA_MISMATCH",
                                     "detail": {"missing_tables": missing_tables,
                                                "missing_columns": missing_columns}})
            return report

        duplicate_count = conn.execute("""
            SELECT COUNT(*) FROM (
              SELECT instrument_id, timeframe, candle_time
              FROM candles GROUP BY instrument_id, timeframe, candle_time HAVING COUNT(*) > 1
            )
        """).fetchone()[0]
        timeframe_rows = conn.execute(
            "SELECT timeframe, COUNT(*) AS n FROM candles GROUP BY timeframe ORDER BY timeframe"
        ).fetchall()
        report["structural_checks"]["duplicate_candle_keys"] = duplicate_count
        report["structural_checks"]["timeframes"] = [
            {"timeframe": r["timeframe"], "rows": r["n"]} for r in timeframe_rows
        ]
        unexpected_timeframes = [r["timeframe"] for r in timeframe_rows if r["timeframe"] != "1d"]
        run_statuses = conn.execute(
            "SELECT status, COUNT(*) AS n FROM download_runs GROUP BY status ORDER BY status"
        ).fetchall()
        failed_runs = conn.execute("""
            SELECT d.instrument_id, d.status, d.error, d.finished_at_utc
            FROM download_runs d
            JOIN (
                SELECT instrument_id, MAX(run_id) AS latest_run_id
                FROM download_runs GROUP BY instrument_id
            ) latest ON latest.latest_run_id = d.run_id
            WHERE d.status != 'success'
            ORDER BY d.instrument_id
        """).fetchall()
        report["structural_checks"]["unexpected_timeframes"] = unexpected_timeframes
        report["structural_checks"]["download_run_statuses"] = [
            {"status": r["status"], "runs": r["n"]} for r in run_statuses
        ]
        report["structural_checks"]["non_success_download_runs_sample"] = [
            dict(r) for r in failed_runs
        ]
        if unexpected_timeframes:
            report["issues"].append({
                "severity": "WARNING", "code": "UNEXPECTED_TIMEFRAME",
                "detail": unexpected_timeframes
            })
            if report["overall_status"] == "PASS":
                report["overall_status"] = "PASS_WITH_WARNINGS"
        if failed_runs:
            report["issues"].append({
                "severity": "WARNING", "code": "NON_SUCCESS_DOWNLOAD_RUNS",
                "detail": [dict(r) for r in failed_runs]
            })
            if report["overall_status"] == "PASS":
                report["overall_status"] = "PASS_WITH_WARNINGS"
        if duplicate_count:
            report["overall_status"] = "BLOCKED"
            report["issues"].append({"severity": "BLOCKER", "code": "DUPLICATE_CANDLE_KEYS",
                                     "detail": duplicate_count})

        metadata = {r["instrument_id"]: dict(r) for r in conn.execute("SELECT * FROM instruments")}
        missing_ids = sorted(set(EXPECTED) - set(metadata))
        unexpected_ids = sorted(set(metadata) - set(EXPECTED))
        report["structural_checks"]["missing_expected_instruments"] = missing_ids
        report["structural_checks"]["unexpected_instruments"] = unexpected_ids
        if missing_ids or unexpected_ids:
            report["issues"].append({"severity": "WARNING", "code": "UNIVERSE_MISMATCH",
                                     "detail": {"missing": missing_ids, "unexpected": unexpected_ids}})

        dates_by_id = {}
        for instrument_id, expected in EXPECTED.items():
            meta = metadata.get(instrument_id)
            if not meta:
                report["instruments"].append({"instrument_id": instrument_id, "status": "BLOCKED",
                                              "error": "Instrument metadata missing"})
                report["overall_status"] = "BLOCKED"
                continue
            rows = conn.execute("""
                SELECT candle_time, open, high, low, close, volume, turnover, is_partial
                FROM candles WHERE instrument_id=? AND timeframe='1d' ORDER BY candle_time
            """, (instrument_id,)).fetchall()
            stamps = [r["candle_time"] for r in rows]
            parsed = [parse_date(s) for s in stamps]
            bad_stamps = [s for s, d in zip(stamps, parsed) if d is None]
            valid_dates = [d for d in parsed if d is not None]
            dates_by_id[instrument_id] = set(valid_dates)
            null_ohlc = sum(any(r[k] is None for k in ("open", "high", "low", "close")) for r in rows)
            invalid_ohlc = sum(
                all(r[k] is not None for k in ("open", "high", "low", "close")) and
                (r["high"] < max(r["open"], r["close"], r["low"]) or
                 r["low"] > min(r["open"], r["close"], r["high"]))
                for r in rows
            )
            zero_price = sum(any(r[k] == 0 for k in ("open", "high", "low", "close")
                                 if r[k] is not None) for r in rows)
            negative_price = sum(any(r[k] < 0 for k in ("open", "high", "low", "close")
                                     if r[k] is not None) for r in rows)
            negative_volume = sum(r["volume"] is not None and r["volume"] < 0 for r in rows)
            null_volume = sum(r["volume"] is None for r in rows)
            null_turnover = sum(r["turnover"] is None for r in rows)
            partial = sum(bool(r["is_partial"]) for r in rows)
            weekend = sum(d.weekday() >= 5 for d in valid_dates)
            weekday_gaps = gaps(valid_dates)
            crypto_gaps = gaps(valid_dates, include_weekends=True) if instrument_id in CRYPTO else []
            return_outliers = close_return_outliers(rows)
            mismatch = {
                "source_or_symbol": meta["source"] != expected.source or meta["source_symbol"] != expected.symbol,
                "series_role": meta["series_role"] != expected.series_role,
                "has_volume": bool(meta["has_volume"]) != expected.has_volume,
            }
            flags = []
            if not rows: flags.append("NO_CANDLES")
            if bad_stamps: flags.append("UNPARSEABLE_TIMESTAMPS")
            if any(mismatch.values()): flags.append("METADATA_MISMATCH")
            if null_ohlc: flags.append("NULL_OHLC")
            if expected.has_volume and null_volume: flags.append("NULL_VOLUME")
            if not expected.has_volume and any(r["volume"] is not None for r in rows):
                flags.append("UNEXPECTED_VOLUME")
            if invalid_ohlc: flags.append("INVALID_OHLC_BOUNDS")
            if zero_price or negative_price: flags.append("ZERO_OR_NEGATIVE_PRICE")
            if negative_volume: flags.append("NEGATIVE_VOLUME")
            if return_outliers: flags.append("EXTREME_CLOSE_RETURN_CANDIDATES")
            if partial: flags.append("POTENTIALLY_PARTIAL_ROWS")
            if weekend and instrument_id not in CRYPTO: flags.append("WEEKEND_BARS_ON_WEEKDAY_MARKET")
            if weekday_gaps: flags.append("CANDIDATE_MISSING_WEEKDAYS")
            if crypto_gaps: flags.append("CRYPTO_CALENDAR_GAPS")

            status = "PASS"
            if not rows or bad_stamps or any(mismatch.values()):
                status = "BLOCKED"
            elif flags:
                status = "PASS_WITH_WARNINGS"
            item = {
                "instrument_id": instrument_id,
                "description": expected.description,
                "source": meta["source"],
                "source_symbol": meta["source_symbol"],
                "series_role": meta["series_role"],
                "rows": len(rows),
                "first_candle": stamps[0] if stamps else None,
                "last_candle": stamps[-1] if stamps else None,
                "null_ohlc_rows": null_ohlc,
                "invalid_ohlc_bounds_rows": invalid_ohlc,
                "zero_price_rows": zero_price,
                "negative_price_rows": negative_price,
                "null_volume_rows": null_volume,
                "null_turnover_rows": null_turnover,
                "negative_volume_rows": negative_volume,
                "extreme_close_return_candidates_count": len(return_outliers),
                "extreme_close_return_candidates": return_outliers[:30],
                "partial_rows": partial,
                "weekend_rows": weekend,
                "candidate_missing_weekdays": weekday_gaps[:40],
                "candidate_missing_weekdays_count": len(weekday_gaps),
                "crypto_missing_calendar_days": crypto_gaps[:40],
                "crypto_missing_calendar_days_count": len(crypto_gaps),
                "bad_timestamp_sample": bad_stamps[:20],
                "metadata_mismatch": mismatch,
                "issues": flags,
                "status": status,
            }
            report["instruments"].append(item)
            for flag in flags:
                report["issues"].append({
                    "severity": "BLOCKER" if status == "BLOCKED" else "WARNING",
                    "code": flag, "instrument_id": instrument_id,
                })
            if status == "BLOCKED":
                report["overall_status"] = "BLOCKED"
            elif status == "PASS_WITH_WARNINGS" and report["overall_status"] == "PASS":
                report["overall_status"] = "PASS_WITH_WARNINGS"

        crypto_weekend_dates = set()
        for crypto_id in CRYPTO:
            crypto_weekend_dates.update(d for d in dates_by_id.get(crypto_id, set()) if d.weekday() >= 5)
        monday_coverage = {}
        for crypto_id in sorted(CRYPTO):
            for market_id in ("SP500_INDEX", "NASDAQ100_INDEX", "IMOEX"):
                market_mondays = sorted(d for d in dates_by_id.get(market_id, set()) if d.weekday() == 0)
                covered = [d for d in market_mondays
                           if d - timedelta(days=1) in dates_by_id.get(crypto_id, set())
                           and d - timedelta(days=2) in dates_by_id.get(crypto_id, set())]
                monday_coverage[crypto_id + "__" + market_id] = {
                    "monday_market_rows": len(market_mondays),
                    "mondays_with_prior_saturday_and_sunday_crypto_rows": len(covered),
                    "ratio": len(covered) / len(market_mondays) if market_mondays else None,
                    "note": "Date-presence diagnostic only; not proof of bar completion/availability before decision."
                }
        report["cross_series"] = {
            "crypto_weekend_dates_present": len(crypto_weekend_dates),
            "noncrypto_weekend_rows": {
                key: sum(d.weekday() >= 5 for d in value)
                for key, value in dates_by_id.items() if key not in CRYPTO
            },
            "monday_crypto_weekend_coverage": monday_coverage,
            "same_date_close_synchronization_required": False,
        }
    finally:
        conn.close()
    return report


def render_markdown(report):
    lines = [
        "# Global Macro Dataset Audit", "",
        "- Generated UTC: " + report["generated_at_utc"],
        "- Database: " + report["database"],
        "- Read-only: " + str(report["read_only"]),
        "- Overall status: **" + report["overall_status"] + "**", "",
        "This audit does not repair, delete, fill, resample or transform source candles.",
        "Different daily close times are accepted; same-date bars are not assumed simultaneous.",
        "Crypto weekend candles are expected to remain in raw history.",
        "Weekday gaps are candidates for review, not confirmed missing sessions, because exchange calendars are not yet loaded.",
        "",
        "The Yahoo adapter converts timezone-aware bar labels to UTC but does not retain original exchange timezone/session-close metadata in dedicated columns. MOEX begin/end values are retained as returned. Exact intraday synchronization cannot be recovered from daily OHLC alone.",
        "",
        "## Structural checks", "",
        json.dumps(report.get("structural_checks", {}), ensure_ascii=False, indent=2), "",
        "## Instrument results", "",
        "| Instrument | Rows | First | Last | NULL OHLC | Invalid OHLC | Weekend | Weekday-gap candidates | Status |",
        "|---|---:|---|---|---:|---:|---:|---:|---|",
    ]
    for item in report.get("instruments", []):
        lines.append(
            "| " + str(item.get("instrument_id")) + " | " + str(item.get("rows", 0)) +
            " | " + str(item.get("first_candle") or "—") + " | " + str(item.get("last_candle") or "—") +
            " | " + str(item.get("null_ohlc_rows", 0)) + " | " +
            str(item.get("invalid_ohlc_bounds_rows", 0)) + " | " +
            str(item.get("weekend_rows", 0)) + " | " +
            str(item.get("candidate_missing_weekdays_count", 0)) + " | " + str(item.get("status")) + " |"
        )
    lines += [
        "", "## Cross-series calendar diagnostics", "",
        json.dumps(report.get("cross_series", {}), ensure_ascii=False, indent=2), "",
        "## Processing contract", "",
        "- Preserve raw BTC/ETH Saturday and Sunday candles.",
        "- Build decision rows on the calendar of the market being evaluated/traded.",
        "- For Monday decisions, weekend crypto movement may be represented from Friday close to the latest fully completed weekend candle.",
        "- Enforce information-availability cutoffs; same-date labels do not prove a close was known at decision time.",
        "- Do not synthesize bars or zero returns for closed markets.",
        "- Use a conservative lag or intraday source if exact opening-time synchronization is required.",
        "", "## Issues", ""
    ]
    if report["issues"]:
        for issue in report["issues"]:
            suffix = " (" + issue["instrument_id"] + ")" if issue.get("instrument_id") else ""
            lines.append("- **" + issue["severity"] + " / " + issue["code"] + "**" + suffix)
    else:
        lines.append("- No issues detected by implemented checks.")
    lines += ["", "Full machine-readable report: audit_report.json."]
    return "\n".join(lines)


def main():
    args = parse_args()
    db_path = Path(args.db_path)
    if not db_path.is_absolute():
        db_path = PROJECT_ROOT / db_path
    output_dir = Path(args.output_dir) if args.output_dir else db_path.parent
    if not output_dir.is_absolute():
        output_dir = PROJECT_ROOT / output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    report = audit_database(db_path)
    (output_dir / "audit_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (output_dir / "audit_report.md").write_text(render_markdown(report) + "\n", encoding="utf-8")
    print("GLOBAL MACRO DATA AUDIT: " + report["overall_status"])
    print("Database: " + str(db_path))
    print("Reports: " + str(output_dir / "audit_report.md") + " and audit_report.json")
    print("Instruments: " + str(len(report.get("instruments", []))))
    print("Issues: " + str(len(report.get("issues", []))))
    return 0 if report["overall_status"] != "BLOCKED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
