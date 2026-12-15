from __future__ import annotations

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROCESSED = ROOT / "data/gm_dataset/global_macro_processed.sqlite"
DEFAULT_PANEL = ROOT / "data/gm_dataset/global_macro_decision_panel.sqlite"
DEFAULT_JSON = ROOT / "data/gm_dataset/stage2_batch4/stage2_batch4_data_gate.json"
DEFAULT_REPORT = ROOT / "docs/research/global_macro_trading/reports/stage2_batch4_data_gate.md"

# Frozen P4 universe only. Do not add factors or substitute proxies here.
REQUIRED = ("IMOEX", "BRENT_FUT_YAHOO", "CNYRUB_TOM", "RGBI")
RESIDUAL_SOURCES = ("IMOEX", "BRENT_FUT_YAHOO", "CNYRUB_TOM")
TARGET = "RGBI"
MIN_TRAIN = 756
MAX_FEATURE_AGE_DAYS = 3
HORIZONS = (5, 20)
OWN_HISTORY = (1, 5, 20)


def readonly(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"SQLite database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def metadata(conn: sqlite3.Connection) -> dict[str, str]:
    return {r["key"]: r["value"] for r in conn.execute("SELECT key,value FROM metadata")}


def load_series(conn: sqlite3.Connection, instrument_id: str) -> dict:
    rows = conn.execute(
        """SELECT observation_date, close, status, continuity_segment, source_candle_time
           FROM observations WHERE instrument_id=?
           ORDER BY observation_date, source_candle_time""",
        (instrument_id,),
    ).fetchall()
    # Match the canonical Stage 2 daily-series convention: one final row per date.
    by_day = {str(r["observation_date"])[:10]: dict(r) for r in rows}
    usable = [
        by_day[d] for d in sorted(by_day)
        if by_day[d]["status"] == "USABLE"
        and by_day[d]["close"] is not None
        and float(by_day[d]["close"]) > 0
    ]
    dates = pd.to_datetime([r["observation_date"] for r in usable])
    closes = np.asarray([float(r["close"]) for r in usable], dtype=float)
    segments = np.asarray([int(r["continuity_segment"]) for r in usable], dtype=int)
    intervals = []
    for i in range(1, len(usable)):
        # A return is valid only inside one accepted continuity segment.
        if segments[i] != segments[i - 1]:
            continue
        intervals.append({
            "start": dates[i - 1],
            "end": dates[i],
            "return": float(np.log(closes[i] / closes[i - 1])),
            "segment": int(segments[i]),
        })
    return {
        "dates": dates, "close": closes, "segments": segments,
        "intervals": intervals, "usable_n": len(usable),
        "first": dates[0].strftime("%Y-%m-%d") if len(dates) else None,
        "last": dates[-1].strftime("%Y-%m-%d") if len(dates) else None,
    }


def common_source_intervals(series: dict[str, dict]) -> list[dict]:
    """Build returns over identical consecutive shared-close anchors for all sources."""
    date_maps = {
        iid: {d: i for i, d in enumerate(series[iid]["dates"])}
        for iid in RESIDUAL_SOURCES
    }
    shared_dates = sorted(set.intersection(*(set(m) for m in date_maps.values())))
    out = []
    for start, end in zip(shared_dates, shared_dates[1:]):
        row = {"start": start, "end": end}
        valid = True
        for iid, key in (("IMOEX", "imoex_return"),
                         ("BRENT_FUT_YAHOO", "brent_return"),
                         ("CNYRUB_TOM", "cnyrub_return")):
            a, b = date_maps[iid][start], date_maps[iid][end]
            item = series[iid]
            if item["segments"][a] != item["segments"][b]:
                valid = False
                break
            if item["close"][a] <= 0 or item["close"][b] <= 0:
                valid = False
                break
            row[key] = float(np.log(item["close"][b] / item["close"][a]))
        if valid:
            out.append(row)
    return out


def prior_index(series: dict, decision: str) -> int:
    return int(series["dates"].searchsorted(pd.Timestamp(decision), side="left") - 1)


def trailing_return(series: dict, decision: str, horizon: int) -> float:
    prior = prior_index(series, decision)
    start = prior - horizon + 1
    if start < 1:
        return np.nan
    if not np.all(series["segments"][start - 1:prior + 1] == series["segments"][start - 1]):
        return np.nan
    closes = series["close"]
    return float(np.log(closes[prior] / closes[start - 1]))


def forward_target(series: dict, decision: str, horizon: int) -> tuple[float, str | None]:
    dates, closes, segments = series["dates"], series["close"], series["segments"]
    start = int(dates.searchsorted(pd.Timestamp(decision), side="right"))
    prior, end = start - 1, start + horizon - 1
    if prior < 0 or end >= len(dates):
        return np.nan, None
    if not np.all(segments[prior:end + 1] == segments[prior]):
        return np.nan, None
    return float(np.log(closes[end] / closes[start - 1])), dates[end].strftime("%Y-%m-%d")


def _lineage(processed_meta: dict, panel_meta: dict) -> dict:
    return {
        "processing_version_match": bool(
            processed_meta.get("processing_version")
            and processed_meta.get("processing_version") == panel_meta.get("source_processing_version")
        ),
        "sample_upper_bound_match": bool(
            processed_meta.get("sample_upper_bound_inclusive")
            and processed_meta.get("sample_upper_bound_inclusive") == panel_meta.get("sample_upper_bound_inclusive")
        ),
        "source_inventory_fingerprint_match": bool(
            processed_meta.get("source_inventory_fingerprint")
            and processed_meta.get("source_inventory_fingerprint") == panel_meta.get("source_inventory_fingerprint")
        ),
    }


def build(processed_path: Path = DEFAULT_PROCESSED, panel_path: Path = DEFAULT_PANEL) -> dict:
    with closing(readonly(processed_path)) as conn:
        pm = metadata(conn)
        instruments = {r["instrument_id"]: dict(r) for r in conn.execute("SELECT * FROM instruments")}
        status_counts = {}
        series = {}
        missing = sorted(set(REQUIRED) - set(instruments))
        for iid in REQUIRED:
            if iid not in instruments:
                continue
            status_counts[iid] = {
                r["status"]: int(r["n"]) for r in conn.execute(
                    "SELECT status,COUNT(*) n FROM observations WHERE instrument_id=? GROUP BY status",
                    (iid,),
                )
            }
            series[iid] = load_series(conn, iid)

    with closing(readonly(panel_path)) as conn:
        dm = metadata(conn)
        decision_rows = conn.execute(
            "SELECT decision_date FROM decision_points ORDER BY decision_date"
        ).fetchall()
        decision_dates = [r["decision_date"] for r in decision_rows]
        calendar = conn.execute(
            "SELECT COUNT(*) n,MIN(decision_date) first_date,MAX(decision_date) last_date FROM decision_points"
        ).fetchone()

    lineage = _lineage(pm, dm)
    empty = [iid for iid in REQUIRED if iid in series and series[iid]["usable_n"] == 0]
    common = common_source_intervals(series) if not missing and not empty else []
    common_by_end = {x["end"]: x for x in common}
    common_dates = sorted(common_by_end)

    # Per-decision availability diagnostics. All four series must be fresh;
    # the three source returns must be from the exact same start/end interval.
    matched = []
    rejection = {
        "no_prior_common_source_interval": 0,
        "stale_common_source_interval": 0,
        "stale_rgbi_observation": 0,
        "missing_rgbi_history": 0,
        "invalid_rgbi_h5": 0,
        "invalid_rgbi_h20": 0,
    }
    for decision in decision_dates:
        d = pd.Timestamp(decision)
        prior_common = [end for end in common_dates if end < d]
        if not prior_common:
            rejection["no_prior_common_source_interval"] += 1
            continue
        end = prior_common[-1]
        source = common_by_end[end]
        source_age = int((d - end).days)
        if source_age > MAX_FEATURE_AGE_DAYS:
            rejection["stale_common_source_interval"] += 1
            continue
        rgb_idx = prior_index(series[TARGET], decision)
        if rgb_idx < 0:
            rejection["missing_rgbi_history"] += 1
            continue
        rgb_date = series[TARGET]["dates"][rgb_idx]
        rgb_age = int((d - rgb_date).days)
        if rgb_age > MAX_FEATURE_AGE_DAYS:
            rejection["stale_rgbi_observation"] += 1
            continue
        own = {h: trailing_return(series[TARGET], decision, h) for h in OWN_HISTORY}
        if not all(np.isfinite(v) for v in own.values()):
            rejection["missing_rgbi_history"] += 1
            continue
        targets = {h: forward_target(series[TARGET], decision, h) for h in HORIZONS}
        if not np.isfinite(targets[5][0]):
            rejection["invalid_rgbi_h5"] += 1
        if not np.isfinite(targets[20][0]):
            rejection["invalid_rgbi_h20"] += 1
        matched.append({
            "decision_date": decision,
            "source_interval_start": source["start"].strftime("%Y-%m-%d"),
            "source_interval_end": source["end"].strftime("%Y-%m-%d"),
            "source_age_days": source_age,
            "rgbi_observation_date": rgb_date.strftime("%Y-%m-%d"),
            "rgbi_age_days": rgb_age,
            "brent_return": source["brent_return"],
            "cnyrub_return": source["cnyrub_return"],
            "imoex_return": source["imoex_return"],
            "rgbi_own_history": own,
            "target_h5_valid": bool(np.isfinite(targets[5][0])),
            "target_h5_end": targets[5][1],
            "target_h20_valid": bool(np.isfinite(targets[20][0])),
            "target_h20_end": targets[20][1],
            "common_interval_end": end,
        })

    # Count prior common source intervals available to the nested expanding OLS.
    # The current row is excluded: residual for t must use only observations < t.
    for row in matched:
        current_end = pd.Timestamp(row["source_interval_end"])
        row["prior_common_source_n"] = sum(end < current_end for end in common_dates)
        row["nested_residual_ready"] = row["prior_common_source_n"] >= MIN_TRAIN

    ready = [r for r in matched if r["nested_residual_ready"] and r["target_h5_valid"]]
    h20_ready = [r for r in matched if r["nested_residual_ready"] and r["target_h20_valid"]]

    # Estimate expanding monthly OOS availability with full target-end purge.
    # This is a coverage diagnostic, not model fitting or an empirical verdict.
    monthly = {}
    for decision in decision_dates:
        month = str(decision)[:7]
        monthly.setdefault(month, []).append(decision)
    monthly_oos = []
    for month, dates in sorted(monthly.items()):
        cutoff = pd.Timestamp(min(dates))
        train_h5 = [
            r for r in matched
            if pd.Timestamp(r["decision_date"]) < cutoff
            and r["target_h5_valid"]
            and r["target_h5_end"] is not None
            and pd.Timestamp(r["target_h5_end"]) < cutoff
            and r["nested_residual_ready"]
        ]
        test = [r for r in ready if str(r["decision_date"])[:7] == month]
        if len(train_h5) >= MIN_TRAIN and test:
            monthly_oos.append({"month": month, "train_h5_n": len(train_h5), "test_h5_n": len(test)})

    source_counts = {
        iid: {
            "usable_n": series[iid]["usable_n"],
            "first_usable": series[iid]["first"],
            "last_usable": series[iid]["last"],
            "counts_by_status": status_counts.get(iid, {}),
            "instrument_metadata": instruments[iid],
        }
        for iid in REQUIRED if iid in series
    }
    continuity = {
        iid: {
            "usable_observations": series[iid]["usable_n"],
            "valid_within_segment_return_intervals": len(series[iid]["intervals"]),
            "segment_breaks_between_usable_rows": max(0, series[iid]["usable_n"] - 1 - len(series[iid]["intervals"])),
        }
        for iid in REQUIRED if iid in series
    }
    interval_coverage = {
        "common_exact_source_intervals": len(common),
        "first_common_interval_end": common_dates[0].strftime("%Y-%m-%d") if common_dates else None,
        "last_common_interval_end": common_dates[-1].strftime("%Y-%m-%d") if common_dates else None,
        "common_interval_definition": "Exact equality of prior usable close date and current usable close date across IMOEX, Brent and CNY/RUB; continuity-segment transitions excluded.",
    }
    checks = {
        "processed_panel_lineage": all(lineage.values()),
        "all_four_instruments_present": not missing and not empty,
        "common_source_intervals_exist": len(common) > MIN_TRAIN,
        "fresh_matched_decisions_exist": len(matched) > 0,
        "nested_residual_training_possible": any(r["nested_residual_ready"] for r in matched),
        "matched_h5_oos_coverage_exists": len(monthly_oos) > 0,
        "rgbi_h20_coverage_exists": len(h20_ready) > 0,
    }
    # The frozen design requires "adequate" matched OOS coverage but deliberately
    # does not define a numerical minimum. Do not invent one in code: require
    # owner review of the reported monthly fold counts before manual promotion.
    status = "REVIEW_REQUIRED" if all(checks.values()) else "BLOCKED"

    return {
        "gate_status": status,
        "manual_review_required": status == "REVIEW_REQUIRED",
        "manual_review_instruction": (
            "Review monthly_oos_folds_with_h5_after_756_train_and_purge_n and the per-month counts. "
            "The frozen design sets no numerical minimum for adequate matched OOS coverage. "
            "Only the owner may change gate_status to PASS in this JSON after judging coverage adequate; "
            "do not change the frozen design or automatic checks."
        ) if status == "REVIEW_REQUIRED" else None,
        "automatic_checks": checks,
        "lineage": lineage,
        "required_instruments": list(REQUIRED),
        "missing_instruments": missing,
        "empty_instruments": empty,
        "instrument_coverage": source_counts,
        "continuity": continuity,
        "source_interval_coverage": interval_coverage,
        "decision_calendar": {
            "n": int(calendar["n"]), "first": calendar["first_date"], "last": calendar["last_date"],
        },
        "decision_coverage": {
            "fresh_exact_interval_and_rgbi_history_n": len(matched),
            "nested_residual_ready_n": sum(r["nested_residual_ready"] for r in matched),
            "h5_valid_after_nested_residual_n": len(ready),
            "h20_valid_after_nested_residual_n": len(h20_ready),
            "monthly_oos_folds_with_h5_after_756_train_and_purge_n": len(monthly_oos),
            "monthly_oos_folds": monthly_oos,
            "rejection_counts": rejection,
        },
        "matched_decision_diagnostics": matched,
        "processed_metadata": pm,
        "decision_panel_metadata": dm,
        "interpretation": [
            "PASS means data readiness only. It is not model execution, statistical evidence, SURVIVED or KILLED.",
            "The residual model itself is not fitted by this gate.",
            "No factors beyond IMOEX, Brent, CNY/RUB and RGBI are read or evaluated.",
            "The 756 threshold is the frozen minimum for the expanding nested residual; no new OOS minimum has been invented.",
        ],
    }


def render_report(result: dict) -> str:
    lines = [
        "# Stage 2 / Batch 4 — P4 focused Data Gate", "",
        f"**Gate status: {result['gate_status']}**", "",
        "Read-only, hypothesis-specific readiness checks. Reuses Stage 0 processed data and the canonical decision panel; no broad audit, model fitting, hypothesis testing or data mutation.", "",
        "## Scope", "",
        "- IMOEX log returns; Brent log returns; CNY/RUB log returns; RGBI target/history only.",
        "- S&P 500 and all other unapproved factors are excluded.",
        "- Exact common source intervals are required; matching date labels alone is insufficient.",
        "- Decision features use observations strictly before the decision date; maximum age is 3 calendar days.",
        "- Nested expanding residual training minimum: 756 prior common source intervals.", "",
        "## Lineage", "",
    ]
    lines += [f"- {k}: {'PASS' if v else 'FAIL'}" for k, v in result["lineage"].items()]
    lines += ["", "## Automatic checks", ""]
    lines += [f"- {k}: {'PASS' if v else 'FAIL'}" for k, v in result["automatic_checks"].items()]
    lines += ["", "## Instrument coverage", "", "| Instrument | Usable N | First | Last | Continuity breaks |", "|---|---:|---|---|---:|"]
    for iid in result["required_instruments"]:
        v = result["instrument_coverage"].get(iid, {})
        c = result["continuity"].get(iid, {})
        lines.append(f"| {iid} | {v.get('usable_n', 0)} | {v.get('first_usable') or '—'} | {v.get('last_usable') or '—'} | {c.get('segment_breaks_between_usable_rows', '—')} |")
    ic = result["source_interval_coverage"]
    lines += ["", "## Exact source-interval coverage", "",
        f"- Common intervals: {ic['common_exact_source_intervals']}",
        f"- First/last interval end: {ic['first_common_interval_end']} / {ic['last_common_interval_end']}",
        f"- Definition: {ic['common_interval_definition']}", "",
        "## Matched decision and target coverage", ""]
    dc = result["decision_coverage"]
    for key in ("fresh_exact_interval_and_rgbi_history_n", "nested_residual_ready_n",
                "h5_valid_after_nested_residual_n", "h20_valid_after_nested_residual_n",
                "monthly_oos_folds_with_h5_after_756_train_and_purge_n"):
        lines.append(f"- {key}: {dc[key]}")
    lines += ["", "### Monthly H5 OOS availability", "", "| Month | Purged train N | Matched test N |", "|---|---:|---:|"]
    for row in dc["monthly_oos_folds"]:
        lines.append(f"| {row['month']} | {row['train_h5_n']} | {row['test_h5_n']} |")
    lines += ["", "### Exclusions by reason", ""]
    lines += [f"- {k}: {v}" for k, v in dc["rejection_counts"].items()]
    lines += ["", "## Decision", "",
        "- REVIEW_REQUIRED means all automatic checks pass, but the owner must review monthly matched H5 OOS coverage. The frozen design does not specify a numeric minimum for adequacy.",
        "- After review, the owner may manually change gate_status to PASS in the JSON only; do not alter automatic checks or the frozen design.",
        "- BLOCKED means one or more automatic checks failed.",
        "- The expanding residual, target models, bootstrap and OOS metrics have not been run.",
        "- No empirical verdict is assigned by this gate.", ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="P4 focused read-only data readiness gate")
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_PROCESSED)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_PANEL)
    parser.add_argument("--json", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    result = build(args.processed_db, args.decision_panel_db)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    report = render_report(result)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(report, encoding="utf-8")
    print(f"P4 Data Gate: {result['gate_status']}")
    print(f"Report: {args.report}")
    print(f"JSON: {args.json}")


if __name__ == "__main__":
    main()
