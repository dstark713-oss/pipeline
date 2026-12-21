from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DEFAULT = ROOT / "data" / "gm_dataset" / "global_macro.sqlite"
OUT_DEFAULT = ROOT / "data" / "gm_dataset" / "global_macro_processed.sqlite"
CUTOFF = date(2026, 12, 1)
PROCESSING_VERSION = "2026-12-14-mox-working-saturday-v5"
CRYPTO = {"BTCUSDT_SPOT", "ETHUSDT_SPOT"}
YIELDS = {"US10Y", "US5Y", "US13W"}
MOEX = {"CNYRUB_TOM", "IMOEX", "RGBI", "CNYRUBF", "IMOEXF"}
COMMODITIES = {"BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO"}
# Official MOEX working Saturdays present in the source history. These are real
# trading sessions, not weekend noise; preserve their closes and return continuity.
MOEX_WORKING_SATURDAYS = {
    date(2016, 2, 20),
    date(2018, 4, 28),
    date(2018, 6, 9),
    date(2018, 12, 29),
    date(2021, 2, 20),
    date(2024, 4, 27),
    date(2024, 11, 2),
    date(2024, 12, 28),
    date(2025, 11, 1),
}


def parse_day(value: str) -> date:
    return date.fromisoformat(str(value)[:10])


def is_ohlc_valid(row) -> bool:
    values = [row[k] for k in ("open", "high", "low", "close")]
    if any(v is None for v in values):
        return False
    o, h, l, c = values
    return h >= max(o, c, l) and l <= min(o, c, h)


def classify(row, cutoff: date = CUTOFF) -> tuple[str, str, bool]:
    """Return status, reason code, and whether a bad row breaks return continuity."""
    instrument = row["instrument_id"]
    day = parse_day(row["candle_time"])

    if day > CUTOFF:
        return "EXCLUDED", "AFTER_SAMPLE_CUTOFF", False
    if row["is_partial"]:
        return "EXCLUDED", "PARTIAL_BAR", True

    if instrument == "GOLD_FUT_YAHOO" and day < date(2012, 1, 1):
        return "EXCLUDED", "GOLD_PRE_2012_CUTOFF", True

    if instrument in MOEX and day.weekday() >= 5 and day not in MOEX_WORKING_SATURDAYS:
        # Unscheduled weekend-labelled observations are excluded and break continuity.
        # Official working Saturdays remain ordinary usable observations.
        return "EXCLUDED", "MOEX_WEEKEND_EVENT_NOT_DAILY_CLOSE", True

    if instrument not in CRYPTO and day.weekday() >= 5 and instrument not in MOEX:
        return "EXCLUDED", "NON_CRYPTO_WEEKEND_OBSERVATION", False

    if all(row[k] is None for k in ("open", "high", "low", "close")):
        return "EXCLUDED", "EMPTY_PLACEHOLDER", True

    if instrument == "COPPER_FUT_YAHOO" and day == date(2019, 5, 17):
        return "MASKED", "COPPER_APPROVED_2019_05_17_MASK", True

    if instrument == "US13W" and (
        day == date(2020, 3, 25)
        or any(row[k] is not None and row[k] <= 0 for k in ("open", "high", "low", "close"))
    ):
        return "MASKED", "US13W_MARCH_2020_ANOMALY", True

    if not is_ohlc_valid(row):
        return "MASKED", "OHLC_BOUND_VIOLATION", True

    return "USABLE", "OK", False


def connect_readonly(path: Path):
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def source_fingerprint(conn) -> str:
    rows = conn.execute("""
        SELECT instrument_id, timeframe, COUNT(*), MIN(candle_time), MAX(candle_time)
        FROM candles GROUP BY instrument_id, timeframe ORDER BY instrument_id, timeframe
    """).fetchall()
    return hashlib.sha256(json.dumps([tuple(r) for r in rows], sort_keys=True).encode()).hexdigest()


def process(raw_path: Path, output_path: Path, cutoff: date = CUTOFF) -> dict:
    if raw_path.resolve() == output_path.resolve():
        raise ValueError("Processed output must not overwrite the raw SQLite database.")
    raw = connect_readonly(raw_path)
    try:
        fingerprint = source_fingerprint(raw)
        instruments = {
            r["instrument_id"]: dict(r)
            for r in raw.execute("SELECT * FROM instruments ORDER BY instrument_id")
        }
        rows = raw.execute("""
            SELECT * FROM candles
            WHERE timeframe='1d' AND candle_time < ?
            ORDER BY instrument_id, candle_time
        """, ((cutoff + timedelta(days=1)).isoformat(),)).fetchall()
        raw_count = len(rows)
    finally:
        raw.close()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        output_path.unlink()
    out = sqlite3.connect(output_path)
    out.row_factory = sqlite3.Row
    out.executescript("""
        CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE instruments (
            instrument_id TEXT PRIMARY KEY, source TEXT, source_symbol TEXT,
            description TEXT, series_role TEXT, has_volume INTEGER
        );
        CREATE TABLE observations (
            instrument_id TEXT NOT NULL, observation_date TEXT NOT NULL,
            source_candle_time TEXT NOT NULL, candle_end TEXT,
            open REAL, high REAL, low REAL, close REAL,
            volume REAL, turnover REAL,
            status TEXT NOT NULL, reason_code TEXT NOT NULL,
            close_return_from_prev_observation REAL,
            close_change_from_prev_observation REAL,
            yield_change_bps_from_prev_observation REAL,
            close_return_start_date TEXT,
            calendar_gap_days INTEGER,
            continuity_segment INTEGER NOT NULL,
            source_payload_sha256 TEXT,
            processing_version TEXT NOT NULL,
            PRIMARY KEY (instrument_id, source_candle_time)
        );
        CREATE INDEX idx_observations_date ON observations(observation_date);
        CREATE INDEX idx_observations_instrument_date
            ON observations(instrument_id, observation_date);
    """)
    out.executemany("""
        INSERT INTO instruments VALUES (?, ?, ?, ?, ?, ?)
    """, [
        (k, v["source"], v["source_symbol"], v["description"],
         v["series_role"], v["has_volume"])
        for k, v in instruments.items()
    ])

    counts = {}
    previous = {}
    continuity_segments = {}
    for row in rows:
        instrument = row["instrument_id"]
        day = parse_day(row["candle_time"])
        status, reason, break_chain = classify(row, cutoff)
        counts.setdefault(instrument, {})
        counts[instrument][status] = counts[instrument].get(status, 0) + 1

        values = {k: row[k] for k in ("open", "high", "low", "close", "volume", "turnover")}
        usable = status == "USABLE"
        prior = previous.get(instrument)
        ret = change = yield_bps = gap = return_start_date = None
        segment = continuity_segments.setdefault(instrument, 0)

        is_volume_proxy = instruments[instrument]["series_role"] == "volume_proxy"
        if usable and values["close"] is not None and prior is not None and not is_volume_proxy:
            prior_day, prior_close = prior
            gap = (day - prior_day).days
            return_start_date = prior_day.isoformat()
            if prior_close not in (None, 0):
                change = values["close"] - prior_close
                if instrument in YIELDS:
                    # Yahoo ^TNX/^FVX/^IRX values are conventionally yield x10:
                    # one index-point change equals ten basis points.
                    yield_bps = change * 10.0
                else:
                    ret = values["close"] / prior_close - 1.0

        if status != "USABLE":
            # Excluded and masked observations remain in the audit table, but
            # their price/volume fields cannot leak into research features.
            values = {k: None for k in values}
            if status == "MASKED" or break_chain:
                previous.pop(instrument, None)
                continuity_segments[instrument] = segment + 1
        elif values["close"] is not None:
            previous[instrument] = (day, values["close"])

        out.execute("""
            INSERT INTO observations VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            instrument, day.isoformat(), row["candle_time"], row["candle_end"],
            values["open"], values["high"], values["low"], values["close"],
            values["volume"], values["turnover"], status, reason,
            ret, change if instrument in YIELDS else None, yield_bps,
            return_start_date, gap, segment,
            hashlib.sha256((row["source_payload"] or "").encode("utf-8")).hexdigest(),
            PROCESSING_VERSION,
        ))

    metadata = {
        "processing_version": PROCESSING_VERSION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_database": str(raw_path),
        "source_payload_policy": "Only SHA-256 fingerprints are copied; raw payloads remain in the read-only source database.",
        "source_inventory_fingerprint": fingerprint,
        "sample_upper_bound_inclusive": cutoff.isoformat(),
        "raw_rows_read": str(raw_count),
        "rules": (
            "No forward-fill or synthetic observations. Raw SQLite is read-only. "
            "Crypto weekend observations are retained. Non-crypto weekend observations "
            "are excluded except the registered official MOEX working Saturdays "
            "2016-02-20, 2018-04-28, 2018-06-09, 2018-12-29, 2021-02-20, "
            "2024-04-27, 2024-11-02, 2024-12-28 and 2025-11-01. "
            "Other MOEX weekend events are retained in raw data but excluded from the "
            "ordinary daily-close series. Invalid OHLC rows are fully masked. "
            "Gold starts 2012-01-01. Yield changes are reported in basis points. "
            "Series marked volume_proxy do not produce close-price returns. "
            "Excluded MOEX weekend-labelled events, masked rows, partial bars and empty placeholders break return continuity; ordinary non-crypto weekend closures do not."
        ),
        "counts_by_instrument": json.dumps(counts, sort_keys=True),
    }
    out.executemany("INSERT INTO metadata VALUES (?, ?)", metadata.items())
    out.commit()
    out.close()
    return {
        "output": str(output_path),
        "raw_rows_read": raw_count,
        "counts_by_instrument": counts,
        "source_inventory_fingerprint": fingerprint,
    }


def main():
    parser = argparse.ArgumentParser(description="Build the first conservative processed macro dataset.")
    parser.add_argument("--raw-db", default=str(RAW_DEFAULT))
    parser.add_argument("--output-db", default=str(OUT_DEFAULT))\n    parser.add_argument("--cutoff", default=CUTOFF.isoformat(),\n                        help="Inclusive processing cutoff (YYYY-MM-DD); defaults to the frozen historical cutoff.")
    parser.add_argument("--report", default=str(
        ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "processed_dataset_report.md"
    ))
    args = parser.parse_args()
    cutoff = date.fromisoformat(args.cutoff)\n    result = process(Path(args.raw_db), Path(args.output_db), cutoff)
    report_path = Path(args.report)
    if not report_path.is_absolute():
        report_path = ROOT / report_path
    report_path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Processed Global Macro Dataset",
        "",
        f"- Generated UTC: {datetime.now(timezone.utc).isoformat()}",
        f"- Processing version: {PROCESSING_VERSION}",
        f"- Raw rows read: {result['raw_rows_read']:,}",
        f"- Processed SQLite: {result['output']}",
        f"- Sample upper bound: {cutoff.isoformat()} inclusive",
        f"- Source inventory fingerprint: {result['source_inventory_fingerprint']}",
        "",
        "## Row disposition",
        "",
        "| Instrument | Usable | Masked | Excluded |",
        "| --- | ---: | ---: | ---: |",
    ]
    for instrument, statuses in sorted(result["counts_by_instrument"].items()):
        lines.append(
            f"| {instrument} | {statuses.get('USABLE', 0)} | "
            f"{statuses.get('MASKED', 0)} | {statuses.get('EXCLUDED', 0)} |"
        )
    lines.extend([
        "",
        "## Processing rules",
        "",
        "- Raw SQLite was opened read-only; no raw rows were changed.",
        "- Rows after the sample cutoff are not copied into the processed database.",
        "- Raw source payloads are not copied; only SHA-256 fingerprints are retained.",
        "- No prices were forward-filled, interpolated, or synthesized.",
        "- BTC/ETH weekend observations are retained.",
        "- Non-crypto weekend observations are excluded from the ordinary daily series, except registered official MOEX working Saturdays: 2016-02-20, 2018-04-28, 2018-06-09, 2018-12-29, 2021-02-20, 2024-04-27, 2024-11-02, 2024-12-28 and 2025-11-01.",
        "- Other MOEX weekend events remain in raw history and are excluded from ordinary daily-close features.",
        "- Gold processed history starts 2012-01-01; Brent and Copper use the approved anomaly masks.",
        "- Invalid OHLC rows and the approved US13W/Copper anomalies are fully masked.",
        "- Yield changes are represented in basis points; yield levels are not converted into asset returns.",
        "- CNYRUBF and IMOEXF retain separate volume/turnover observations; no close-price returns are derived for these volume-proxy series.",
        "- Returns/changes retain their exact prior-close date and calendar gap. Masked rows, partial bars, empty placeholders and excluded MOEX weekend-labelled events break continuity; ordinary non-trading weekend closures do not.",
        "",
        "This is a conservative first-pass processing output, not a calendar certification or a research result.",
        "",
    ])
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print("GLOBAL MACRO PROCESSING COMPLETE")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f"Human report: {report_path}")


if __name__ == "__main__":
    main()
