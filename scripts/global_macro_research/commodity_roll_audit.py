from __future__ import annotations

import argparse
import json
import math
import sqlite3
import statistics
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_DEFAULT = ROOT / "data" / "gm_dataset" / "global_macro.sqlite"
REPORT_DEFAULT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "commodity_roll_audit.md"
JSON_DEFAULT = ROOT / "data" / "gm_dataset" / "commodity_roll_audit.json"
CUTOFF = date(2026, 12, 1)
INSTRUMENTS = {
    "BRENT_FUT_YAHOO": {"symbol": "BZ=F", "venue": "ICE Futures Europe"},
    "GOLD_FUT_YAHOO": {"symbol": "GC=F", "venue": "COMEX"},
    "COPPER_FUT_YAHOO": {"symbol": "HG=F", "venue": "COMEX"},
}
OHLC = ("open", "high", "low", "close")
IDENTITY_KEYS = {"contract", "contractsymbol", "expiry", "expiration", "maturity", "symbol", "ticker", "root", "future"}


def parse_day(value: str) -> date:
    return date.fromisoformat(str(value)[:10])


def valid_ohlc(row: dict) -> bool:
    values = [row.get(k) for k in OHLC]
    if any(v is None for v in values):
        return False
    o, h, l, c = values
    return min(o, h, l, c) > 0 and h >= max(o, c, l) and l <= min(o, c, h)


def quantile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    lo, hi = math.floor(position), math.ceil(position)
    if lo == hi:
        return ordered[lo]
    weight = position - lo
    return ordered[lo] * (1.0 - weight) + ordered[hi] * weight


def build_pairs(rows: list[dict]) -> list[dict]:
    pairs, previous = [], None
    for row in rows:
        if not valid_ohlc(row):
            previous = None
            continue
        day = parse_day(row["candle_time"])
        if previous is not None:
            prev_day = parse_day(previous["candle_time"])
            elapsed = max((day - prev_day).days, 1)
            pairs.append({
                "previous_date": prev_day.isoformat(),
                "date": day.isoformat(),
                "previous_close": previous["close"],
                "close": row["close"],
                "elapsed_days": elapsed,
                "log_return": math.log(row["close"] / previous["close"]),
                "volume": row.get("volume"),
                "previous_volume": previous.get("volume"),
                "open_gap_pct": (row["open"] / previous["close"] - 1.0) * 100.0,
                "intraday_range_pct": (row["high"] / row["low"] - 1.0) * 100.0,
            })
        previous = row
    return pairs


def robust_candidates(pairs: list[dict], threshold: float = 8.0) -> list[dict]:
    if len(pairs) < 100:
        return []
    scaled = [p["log_return"] / math.sqrt(max(p["elapsed_days"], 1)) for p in pairs]
    center = statistics.median(scaled)
    mad = statistics.median(abs(x - center) for x in scaled)
    if mad > 1e-12:
        scale, method = mad / 0.67448975, "MAD"
    else:
        iqr = quantile(scaled, .75) - quantile(scaled, .25)
        if iqr <= 1e-12:
            return []
        scale, method = iqr / 1.3489795, "IQR_FALLBACK"
    out = []
    for pair, value in zip(pairs, scaled):
        z = (value - center) / scale
        if abs(z) >= threshold:
            out.append({**pair, "return_pct": (math.exp(pair["log_return"]) - 1) * 100, "robust_z": z, "scale_method": method})
    return sorted(out, key=lambda x: abs(x["robust_z"]), reverse=True)


def add_volume_context(pairs: list[dict], lookback: int = 20) -> list[dict]:
    out = []
    for i, row in enumerate(pairs):
        prior = [x["volume"] for x in pairs[max(0, i-lookback):i] if x["volume"] is not None and x["volume"] > 0]
        future = [x["volume"] for x in pairs[i+1:i+1+lookback] if x["volume"] is not None and x["volume"] > 0]
        baseline = statistics.median(prior) if len(prior) >= 5 else None
        next_base = statistics.median(future) if len(future) >= 5 else None
        volume = row["volume"]
        ratio = volume / baseline if volume is not None and baseline else None
        flags = []
        if ratio is not None and ratio >= 3:
            flags.append("VOLUME_SPIKE_3X")
        ret = (math.exp(row["log_return"]) - 1) * 100
        if abs(ret) >= 2.5:
            flags.append("ABS_CLOSE_RETURN_GE_2_5_PCT")
        if abs(row["open_gap_pct"]) >= 2.5:
            flags.append("ABS_OPEN_GAP_GE_2_5_PCT")
        if row["intraday_range_pct"] >= 2.5:
            flags.append("INTRADAY_RANGE_GE_2_5_PCT")
        out.append({**row, "return_pct": ret, "volume_vs_prior20_median": ratio,
                    "volume_vs_next20_median": volume / next_base if volume is not None and next_base else None,
                    "flags": flags})
    return out


def monthly_windows(rows: list[dict], before: int = 10, after: int = 5) -> list[dict]:
    by_month = defaultdict(list)
    for row in rows:
        by_month[parse_day(row["candle_time"]).strftime("%Y-%m")].append(row)
    keys = sorted(by_month)
    out = []
    for month in keys[:-1]:
        left = by_month[month]
        next_month = (parse_day(left[-1]["candle_time"]).replace(day=28) + timedelta(days=4)).replace(day=1).strftime("%Y-%m")
        right = by_month.get(next_month, [])
        if not right:
            continue
        before_rows, after_rows = left[-before:], right[:after]
        window = before_rows + after_rows
        valid = [r for r in window if valid_ohlc(r)]
        volumes = [r for r in valid if r.get("volume") is not None and r["volume"] > 0]
        before_volumes = [r["volume"] for r in before_rows if r.get("volume") is not None and r["volume"] > 0]
        after_volumes = [r["volume"] for r in after_rows if r.get("volume") is not None and r["volume"] > 0]
        before_median = statistics.median(before_volumes) if before_volumes else None
        after_median = statistics.median(after_volumes) if after_volumes else None
        max_volume = max(volumes, key=lambda r: r["volume"], default=None)
        pairs = build_pairs(window)
        largest = max(pairs, key=lambda p: abs(p["log_return"]), default=None)
        out.append({
            "boundary": f"{month}->{next_month}",
            "window_start": window[0]["candle_time"][:10],
            "window_end": window[-1]["candle_time"][:10],
            "observations": len(window),
            "valid_ohlc_observations": len(valid),
            "positive_volume_observations": len(volumes),
            "pre_boundary_volume_median": before_median,
            "post_boundary_volume_median": after_median,
            "post_vs_pre_volume_median_ratio": after_median / before_median if after_median is not None and before_median is not None and before_median > 0 else None,
            "max_volume_date": max_volume["candle_time"][:10] if max_volume else None,
            "max_volume": max_volume.get("volume") if max_volume else None,
            "largest_abs_return_date": largest["date"] if largest else None,
            "largest_abs_return_pct": (math.exp(largest["log_return"])-1)*100 if largest else None,
        })
    return out


def payload_metadata(rows: list[dict]) -> dict:
    counts, examples = Counter(), []
    normalized_identity = {x.replace("_", "") for x in IDENTITY_KEYS}
    for row in rows:
        try:
            payload = json.loads(row.get("source_payload") or "")
        except (TypeError, json.JSONDecodeError):
            continue
        if not isinstance(payload, dict):
            continue
        keys = {str(k).lower().replace(" ", "").replace("_", "") for k in payload}
        counts.update(keys)
        found = sorted(keys & normalized_identity)
        if found and len(examples) < 20:
            examples.append({"date": row["candle_time"][:10], "keys": found})
    return {"payload_key_frequency": dict(counts.most_common()),
            "contract_identity_fields_found": bool(examples), "contract_identity_examples": examples}


def analyze(conn: sqlite3.Connection, instrument_id: str) -> dict:
    meta = conn.execute("SELECT * FROM instruments WHERE instrument_id=?", (instrument_id,)).fetchone()
    if meta is None:
        raise ValueError(f"Instrument missing: {instrument_id}")
    rows = [dict(r) for r in conn.execute("""
        SELECT instrument_id,timeframe,candle_time,candle_end,open,high,low,close,volume,turnover,is_partial,source_payload
        FROM candles WHERE instrument_id=? AND timeframe='1d' AND substr(candle_time,1,10)<=?
        ORDER BY candle_time
    """, (instrument_id, CUTOFF.isoformat()))]
    valid = [r for r in rows if valid_ohlc(r)]
    pairs = build_pairs(rows)
    contextual = add_volume_context(pairs)
    candidates = robust_candidates(pairs)
    candidate_dates = {x["date"] for x in candidates}
    for row in contextual:
        if row["date"] in candidate_dates:
            row["flags"].append("ROBUST_8_SIGMA_RETURN_CANDIDATE")
    volumes = [r["volume"] for r in rows if r.get("volume") is not None]
    return {
        "instrument_id": instrument_id, "source": meta["source"], "source_symbol": meta["source_symbol"],
        "series_role": meta["series_role"], "venue_reference": INSTRUMENTS[instrument_id]["venue"],
        "rows_total": len(rows), "rows_valid_ohlc": len(valid), "rows_invalid_or_missing_ohlc": len(rows)-len(valid),
        "first_date": rows[0]["candle_time"][:10] if rows else None, "last_date": rows[-1]["candle_time"][:10] if rows else None,
        "volume_non_null_rows": len(volumes), "volume_zero_rows": sum(v == 0 for v in volumes),
        "volume_positive_rows": sum(v > 0 for v in volumes), "return_pairs": len(pairs),
        "robust_8_sigma_candidates": candidates, "monthly_windows": monthly_windows(rows),
        "flagged_observations": [r for r in contextual if r["flags"]],
        "payload_metadata": payload_metadata(rows),
        "limitations": [
            "The normalized Yahoo continuous-ticker rows do not demonstrate the identity of the underlying dated futures contract.",
            "Monthly windows are screening windows, not exchange expiry calendars or inferred roll dates.",
            "Volume changes can support a roll hypothesis but cannot prove a contract switch without dated-contract identity or independent contract-level evidence.",
            "A continuous-series close return may combine outright market movement and a change in represented contract; it is not automatically a same-contract investable return.",
        ],
    }


def run(db_path: Path) -> dict:
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}")
    conn = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    try:
        tables = {r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"candles", "instruments"}.issubset(tables):
            raise ValueError("Required candles/instruments tables are missing.")
        columns = {r["name"] for r in conn.execute("PRAGMA table_info(candles)")}
        required = {"instrument_id","timeframe","candle_time","open","high","low","close","volume","source_payload"}
        if not required.issubset(columns):
            raise ValueError(f"Missing candle columns: {sorted(required-columns)}")
        return {
            "audit_version": "2026-12-10-roll-screen-v1",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "database": str(db_path), "read_only": True, "sample_cutoff_inclusive": CUTOFF.isoformat(),
            "method": {
                "robust_return_threshold": "8 robust standard deviations using MAD, IQR fallback",
                "monthly_window": "last 10 observations of a calendar month plus first 5 observations of next month",
                "volume_spike": "volume >= 3x median of previous 20 positive-volume observations; at least 5 prior observations required",
                "large_move_screen": "absolute close return, previous-close-to-open gap, or intraday range >= 2.5%",
                "continuity": "returns are not calculated across a row with missing or invalid OHLC",
                "mutation": "none; source SQLite opened read-only",
            },
            "instruments": {key: analyze(conn, key) for key in INSTRUMENTS},
        }
    finally:
        conn.close()


def markdown_report(result: dict) -> str:
    out = [
        "# Commodity Continuous-Futures Roll Screen", "",
        f"- Generated UTC: {result['generated_at_utc']}",
        f"- Raw database: {result['database']}", f"- Read-only: {result['read_only']}",
        f"- Sample cutoff: {result['sample_cutoff_inclusive']} inclusive",
        f"- Audit version: {result['audit_version']}", "",
        "## Purpose and interpretation", "",
        "This is a screening report, not a roll reconstruction. It checks the full available series and recurring month-end windows, not only previously identified robust return outliers. No price is adjusted, masked, interpolated, or deleted.",
        "",
        "A roll is not established by a large return or volume spike alone. Evidence must distinguish a same-contract market move, a change in represented contract/term-structure effect, a genuine event-driven shock, and a vendor/data defect. Contract identity requires dated-contract or vendor metadata not present in a generic continuous ticker row.",
        "",
        "## Instrument inventory", "",
        "| Instrument | Symbol | Rows | Valid OHLC | Return pairs | 8σ candidates | Flagged observations | Positive-volume rows |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for key, x in result["instruments"].items():
        out.append(f"| {key} | {x['source_symbol']} | {x['rows_total']} | {x['rows_valid_ohlc']} | {x['return_pairs']} | {len(x['robust_8_sigma_candidates'])} | {len(x['flagged_observations'])} | {x['volume_positive_rows']} |")
    for key, x in result["instruments"].items():
        out += ["", f"## {key}: {x['source_symbol']}", "",
                f"- Coverage: {x['first_date']} to {x['last_date']}; {x['rows_total']} rows, {x['rows_valid_ohlc']} valid OHLC.",
                f"- Volume: {x['volume_non_null_rows']} non-NULL, {x['volume_positive_rows']} positive, {x['volume_zero_rows']} zero.",
                f"- Contract identity fields found in source payload: {x['payload_metadata']['contract_identity_fields_found']}.",
                "- Source payload keys: " + ", ".join(f"{k} ({v})" for k,v in list(x["payload_metadata"]["payload_key_frequency"].items())[:20]) + ".",
                "", "### Monthly boundary screen", "",
                "Mechanical month-end windows, not official expiry dates. Values are screening evidence, not roll labels.", "",
                "| Boundary | Window | Bars | Valid OHLC | Pre vol median | Post vol median | Post/pre vol | Max-volume date | Max volume | Largest abs return date | Return % |",
                "|---|---|---:|---:|---:|---:|---:|---|---:|---|---:|"]
        for w in x["monthly_windows"]:
            pre_vol = f"{w['pre_boundary_volume_median']:.2f}" if w["pre_boundary_volume_median"] is not None else "—"
            post_vol = f"{w['post_boundary_volume_median']:.2f}" if w["post_boundary_volume_median"] is not None else "—"
            ratio = f"{w['post_vs_pre_volume_median_ratio']:.2f}x" if w["post_vs_pre_volume_median_ratio"] is not None else "—"
            out.append(f"| {w['boundary']} | {w['window_start']}–{w['window_end']} | {w['observations']} | {w['valid_ohlc_observations']} | {pre_vol} | {post_vol} | {ratio} | {w['max_volume_date'] or '—'} | {w['max_volume'] if w['max_volume'] is not None else '—'} | {w['largest_abs_return_date'] or '—'} | {w['largest_abs_return_pct'] if w['largest_abs_return_pct'] is not None else '—'} |")
        out += ["", "### Flagged daily observations", "",
                "Flags: volume at least 3x trailing 20-observation median, absolute close return/open gap/intraday range at least 2.5%, or robust 8σ return candidate.", "",
                "| Date | Close return % | Open gap % | Intraday range % | Volume | vs prior 20 median | vs next 20 median | Flags |",
                "|---|---:|---:|---:|---:|---:|---:|---|"]
        for r in x["flagged_observations"]:
            ratio = f"{r['volume_vs_prior20_median']:.2f}x" if r["volume_vs_prior20_median"] is not None else "—"
            next_ratio = f"{r['volume_vs_next20_median']:.2f}x" if r["volume_vs_next20_median"] is not None else "—"
            out.append(f"| {r['date']} | {r['return_pct']:.3f} | {r['open_gap_pct']:.3f} | {r['intraday_range_pct']:.3f} | {r['volume'] if r['volume'] is not None else '—'} | {ratio} | {next_ratio} | {', '.join(r['flags'])} |")
        out += ["", "### Robust return candidates (8σ)", "",
                "| Previous date | Date | Previous close | Close | Return % | Robust z |",
                "|---|---|---:|---:|---:|---:|"]
        for c in x["robust_8_sigma_candidates"]:
            out.append(f"| {c['previous_date']} | {c['date']} | {c['previous_close']:.6g} | {c['close']:.6g} | {c['return_pct']:.3f} | {c['robust_z']:.2f} |")
        out += ["", "### Data limits", ""]
        out.extend(f"- {v}" for v in x["limitations"])
        if x["payload_metadata"]["contract_identity_examples"]:
            out += ["", "Payload identity-key examples:", ""]
            out.extend(f"- {e['date']}: {', '.join(e['keys'])}" for e in x["payload_metadata"]["contract_identity_examples"])
    out += ["", "## Decision gate", "",
            "Do not modify processing rules from this screen alone. For each flagged event and recurring boundary pattern, attach independent dated-contract evidence or official expiry/volume/open-interest evidence. Where contract identity cannot be established, classify the event as unresolved rather than calling it a roll.",
            "",
            "A valid final disposition must be instrument-specific: validated contract-level reconstruction; explicit roll/curve treatment with separately defined return semantics; retain as vendor continuous series with a documented limitation; or exclude from the intended predictive use. Never apply arbitrary back-adjustment.", ""]
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only screen of Yahoo continuous futures for possible roll effects.")
    parser.add_argument("--db-path", default=str(DB_DEFAULT))
    parser.add_argument("--output", default=str(REPORT_DEFAULT))
    parser.add_argument("--json-output", default=str(JSON_DEFAULT))
    args = parser.parse_args()
    result = run(Path(args.db_path))
    report_path, json_path = Path(args.output), Path(args.json_output)
    if not report_path.is_absolute():
        report_path = ROOT / report_path
    if not json_path.is_absolute():
        json_path = ROOT / json_path
    report_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(markdown_report(result), encoding="utf-8")
    json_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {k: {"rows": v["rows_total"], "robust_candidates": len(v["robust_8_sigma_candidates"]),
                   "flagged_observations": len(v["flagged_observations"]), "monthly_windows": len(v["monthly_windows"]),
                   "contract_identity_fields_found": v["payload_metadata"]["contract_identity_fields_found"]}
               for k,v in result["instruments"].items()}
    print("COMMODITY ROLL SCREEN COMPLETE")
    print(json.dumps({"report": str(report_path), "machine_output": str(json_path), "read_only": True, "instruments": summary}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
