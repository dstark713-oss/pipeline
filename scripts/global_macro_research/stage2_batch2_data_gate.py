from __future__ import annotations

import argparse
import json
import sqlite3
import numpy as np
import pandas as pd
from contextlib import closing
from pathlib import Path

from scripts.global_macro_research.stage2_batch2_common import ROOT, readonly, metadata, load_series, common_returns, source_at, forward_target, EXPECTED_VERSION

DEFAULT_PROCESSED = ROOT / "data/gm_dataset/global_macro_processed.sqlite"
DEFAULT_PANEL = ROOT / "data/gm_dataset/global_macro_decision_panel.sqlite"
DEFAULT_JSON = ROOT / "data/gm_dataset/stage2_batch2/stage2_batch2_data_gate.json"
DEFAULT_REPORT = ROOT / "docs/research/global_macro_trading/reports/stage2_batch2_data_gate.md"
REQUIRED = ("BRENT_FUT_YAHOO", "COPPER_FUT_YAHOO", "CNYRUB_TOM", "IMOEX")


def build(processed_path, panel_path):
    with closing(readonly(processed_path)) as c:
        pm = metadata(c)
        instruments = {r["instrument_id"]: dict(r) for r in c.execute("SELECT * FROM instruments")}
        summaries = {}
        jumps = {}
        loaded = {}
        for iid in REQUIRED:
            if iid not in instruments:
                summaries[iid] = {"present": False}
                continue
            rows = c.execute(
                "SELECT status, COUNT(*) n FROM observations WHERE instrument_id=? GROUP BY status",
                (iid,)).fetchall()
            counts = {r["status"]: int(r["n"]) for r in rows}
            series = load_series(c, iid)
            loaded[iid] = series
            valid = []
            for i in range(1, len(series["dates"])):
                previous_close, current_close = series["close"][i-1], series["close"][i]
                if previous_close > 0 and current_close > 0:
                    raw_return = float(np.log(current_close / previous_close))
                    transition = bool(series["segments"][i] != series["segments"][i-1])
                    valid.append((abs(raw_return), series["dates"][i].strftime("%Y-%m-%d"),
                                  raw_return, int(series["segments"][i]),
                                  series["dates"][i-1].strftime("%Y-%m-%d"), transition))
            valid.sort(reverse=True)
            selected = {v[1]: v for v in valid[:20]}
            for v in valid:
                if v[-1]:
                    selected[v[1]] = v
            jumps[iid] = []
            for absolute, end_date, log_return, segment, start_date, transition in sorted(selected.values(), reverse=True):
                payload = [dict(row) for row in c.execute(
                    """SELECT observation_date, source_candle_time, open, high, low, close,
                              status, reason_code, continuity_segment
                       FROM observations WHERE instrument_id=? AND observation_date IN (?,?)
                       ORDER BY observation_date, source_candle_time""",
                    (iid, start_date, end_date)).fetchall()]
                jumps[iid].append({"date": end_date, "interval_start_date": start_date,
                                   "log_return": log_return, "abs_log_return": absolute,
                                   "continuity_segment": segment, "segment_transition": transition,
                                   "source_payload": payload})
            summaries[iid] = {"present": True, "counts_by_status": counts,
                              "first_usable": series["dates"][0].strftime("%Y-%m-%d") if len(series["dates"]) else None,
                              "last_usable": series["dates"][-1].strftime("%Y-%m-%d") if len(series["dates"]) else None,
                              "usable_n": int(len(series["dates"])),
                              "instrument_metadata": instruments[iid]}
    with closing(readonly(panel_path)) as c:
        dm = metadata(c)
        dates = c.execute("SELECT COUNT(*) n, MIN(decision_date) first_date, MAX(decision_date) last_date FROM decision_points").fetchone()
        decision_dates = [r[0] for r in c.execute("SELECT decision_date FROM decision_points ORDER BY decision_date")]
    lineage = {
        "processing_version_match": pm.get("processing_version") == dm.get("source_processing_version") == EXPECTED_VERSION,
        "sample_upper_bound_match": pm.get("sample_upper_bound_inclusive") == dm.get("sample_upper_bound_inclusive"),
        "inventory_fingerprint_match": pm.get("source_inventory_fingerprint") == dm.get("source_inventory_fingerprint"),
    }
    coverage = {}
    for mode, source_a, source_b, targets in [
        ("P2.1", "BRENT_FUT_YAHOO", "COPPER_FUT_YAHOO", ["IMOEX", "CNYRUB_TOM"]),
        ("P2.2", "BRENT_FUT_YAHOO", "CNYRUB_TOM", ["IMOEX"]),
    ]:
        if all(i in loaded for i in (source_a, source_b, *targets)):
            common = common_returns(loaded[source_a], loaded[source_b]).dropna(subset=["return_a", "return_b"])
            matched = 0
            target_counts = {t: {5: 0, 20: 0} for t in targets}
            for decision in decision_dates:
                va, age_a, _ = source_at(common, decision, "return_a")
                vb, age_b, _ = source_at(common, decision, "return_b")
                if np.isfinite(va) and np.isfinite(vb) and age_a <= 3 and age_b <= 3:
                    matched += 1
                    for target in targets:
                        target_series = loaded[target]
                        prior_idx = int(target_series["dates"].searchsorted(pd.Timestamp(decision), side="left") - 1)
                        if prior_idx < 0:
                            continue
                        own_age = (pd.Timestamp(decision) - target_series["dates"][prior_idx]).days
                        if own_age > 3:
                            continue
                        for h in (5, 20):
                            value, _ = forward_target(target_series, decision, h)
                            if np.isfinite(value):
                                target_counts[target][h] += 1
            coverage[mode] = {"common_valid_source_dates": int(len(common)),
                              "matched_fresh_decision_dates": int(matched),
                              "target_valid_counts": target_counts}
        else:
            coverage[mode] = {"status": "BLOCKED_MISSING_SERIES"}
    missing = [k for k, v in summaries.items() if not v.get("present") or v.get("usable_n", 0) == 0]
    coverage_ok = all(
        values.get("matched_fresh_decision_dates", 0) > 0
        and all(counts.get(5, 0) > 0 for counts in values.get("target_valid_counts", {}).values())
        for values in coverage.values()
    )
    auto_pass = all(lineage.values()) and not missing and coverage_ok
    result = {
        "gate_status": "REVIEW_REQUIRED" if auto_pass else "BLOCKED",
        "automatic_checks_pass": auto_pass, "matched_coverage_checks_pass": coverage_ok,
        "human_vendor_roll_review_required": True,
        "review_instruction": "Inspect the top absolute Brent/Copper returns against raw source payload and continuity-segment transitions. Only after resolving/accepting all candidate roll discontinuities, manually change gate_status to PASS. Do not edit prices or mask observations.",
        "lineage": lineage, "missing_or_empty_instruments": missing,
        "instruments": summaries, "matched_coverage": coverage, "largest_absolute_returns": jumps,
        "decision_calendar": {"n": int(dates["n"]), "first": dates["first_date"], "last": dates["last_date"]},
        "processed_metadata": pm, "panel_metadata": dm,
    }
    return result


def main():
    p=argparse.ArgumentParser(description="Focused Stage 2 Batch 2 data and vendor-roll review gate")
    p.add_argument("--processed-db",type=Path,default=DEFAULT_PROCESSED)
    p.add_argument("--decision-panel-db",type=Path,default=DEFAULT_PANEL)
    p.add_argument("--json",type=Path,default=DEFAULT_JSON)
    p.add_argument("--report",type=Path,default=DEFAULT_REPORT)
    a=p.parse_args()
    result=build(a.processed_db,a.decision_panel_db)
    a.json.parent.mkdir(parents=True,exist_ok=True)
    a.json.write_text(json.dumps(result,indent=2,default=str),encoding="utf-8")
    lines=["# Stage 2 / Batch 2 — focused data gate","",
           f"**Gate status: {result['gate_status']}**","",
           "This gate reuses Stage 0. It does not repeat broad data-quality inventories and does not modify SQLite.",
           "Automatic checks establish lineage, instrument availability and matched primary coverage only. Manual vendor-roll review remains mandatory before changing gate_status to PASS.","",
           "## Lineage",""]
    lines += [f"- {k}: {'OK' if v else 'MISMATCH'}" for k,v in result["lineage"].items()]
    lines += ["","## Instrument coverage",""]
    for iid, v in result["instruments"].items():
        lines.append(f"- {iid}: present={v.get('present')}, usable_n={v.get('usable_n')}, dates={v.get('first_usable')}..{v.get('last_usable')}, statuses={v.get('counts_by_status')}")
    lines += ["","## Matched source/target coverage",""]
    for mode, values in result["matched_coverage"].items():
        lines.append(f"- {mode}: {values}")
    lines += ["","## Largest absolute daily log returns","",
              "These are review candidates, not automatically classified roll errors. Inspect the source payload and continuity segments before approval.",""]
    for iid, values in result["largest_absolute_returns"].items():
        lines.append(f"### {iid}")
        for v in values:
            lines.append(f"- {v['interval_start_date']} → {v['date']}: raw_return={v['log_return']:.6g}, abs={v['abs_log_return']:.6g}, segment={v['continuity_segment']}, segment_transition={v['segment_transition']}")
            for payload in v["source_payload"]:
                lines.append(f"  - source payload: {payload}")
    lines += ["","## Decision calendar",
              f"- n={result['decision_calendar']['n']}; {result['decision_calendar']['first']}..{result['decision_calendar']['last']}",
              "","## Required human action",
              "- Review every listed large Brent/Copper move against raw source payload and continuity segment transitions.",
              "- If unresolved vendor-roll ambiguity remains, leave gate_status as REVIEW_REQUIRED or BLOCKED.",
              "- Only after review, change gate_status to PASS in the JSON file. The experiment scripts refuse to run otherwise.",
              ""]
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text("\n".join(lines),encoding="utf-8")
    print(f"Gate: {result['gate_status']}; report: {a.report}; approval JSON: {a.json}")


if __name__=="__main__":
    main()
