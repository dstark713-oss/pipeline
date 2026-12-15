from __future__ import annotations

import argparse
import json
from contextlib import closing
from pathlib import Path

import pandas as pd

from scripts.global_macro_research.stage2_batch3_relative_reaction import (
    ROOT, PROCESSED, PANEL, OUT, readonly, metadata, load_series, prior_index,
    forward_target, RELATIONS, MAX_AGE_DAYS,
)


def build(processed_path: Path, panel_path: Path) -> dict:
    with closing(readonly(processed_path)) as c:
        pm = metadata(c)
        ids = {r[0] for r in c.execute("SELECT instrument_id FROM instruments")}
        counts = {iid: int(c.execute(
            "SELECT COUNT(*) FROM observations WHERE instrument_id=? AND status='USABLE' AND close IS NOT NULL",
            (iid,)).fetchone()[0]) for iid in ids}
        missing = sorted({x for rel in RELATIONS for x in (rel["source"],rel["target"])}-ids)
        series = {iid:load_series(c,iid) for iid in ids.intersection(
            {x for rel in RELATIONS for x in (rel["source"],rel["target"])})}
    with closing(readonly(panel_path)) as c:
        dm=metadata(c)
        decisions=[r[0] for r in c.execute("SELECT decision_date FROM decision_points ORDER BY decision_date")]
    lineage={
        "processing_version_match":pm.get("processing_version")==dm.get("source_processing_version"),
        "sample_upper_bound_match":pm.get("sample_upper_bound_inclusive")==dm.get("sample_upper_bound_inclusive"),
        "source_inventory_fingerprint_match":pm.get("source_inventory_fingerprint")==dm.get("source_inventory_fingerprint"),
    }
    coverage={}
    for rel in RELATIONS:
        key=rel["id"]
        if rel["source"] not in series or rel["target"] not in series:
            coverage[key]={"fresh_feature_rows":0,"valid_h5_targets":0,"valid_h20_targets":0}
            continue
        s,t=series[rel["source"]],series[rel["target"]]
        fresh=valid5=valid20=0
        for d in decisions:
            si,ti=prior_index(s,d),prior_index(t,d)
            if si<0 or ti<0: continue
            age_s=(pd.Timestamp(d)-s["dates"][si]).days
            age_t=(pd.Timestamp(d)-t["dates"][ti]).days
            if age_s>MAX_AGE_DAYS or age_t>MAX_AGE_DAYS: continue
            fresh+=1
            if pd.notna(forward_target(t,d,5)[0]): valid5+=1
            if pd.notna(forward_target(t,d,20)[0]): valid20+=1
        coverage[key]={"fresh_feature_rows":fresh,"valid_h5_targets":valid5,"valid_h20_targets":valid20,
                       "source_usable_n":len(s["dates"]),"target_usable_n":len(t["dates"])}
    coverage_ok=all(v["fresh_feature_rows"]>0 and v["valid_h5_targets"]>0 for v in coverage.values())
    passed=all(lineage.values()) and not missing and coverage_ok and all(counts.get(i,0)>0 for i in ids if i in series)
    return {"gate_status":"PASS" if passed else "BLOCKED","lineage":lineage,
            "missing_required_instruments":missing,"instrument_usable_counts":{i:counts.get(i,0) for i in sorted({x for r in RELATIONS for x in (r["source"],r["target"])})},
            "coverage":coverage,"processing_metadata":pm,"decision_panel_metadata":dm,
            "decision_dates_n":len(decisions)}


def main():
    p=argparse.ArgumentParser(description="Focused Stage 2 Batch 3 lineage/instrument/coverage gate")
    p.add_argument("--processed-db",type=Path,default=PROCESSED)
    p.add_argument("--decision-panel-db",type=Path,default=PANEL)
    p.add_argument("--output-root",type=Path,default=OUT)
    p.add_argument("--report",type=Path,default=ROOT/"docs/research/global_macro_trading/reports/stage2_batch3_data_gate.md")
    a=p.parse_args()
    result=build(a.processed_db,a.decision_panel_db)
    a.output_root.mkdir(parents=True,exist_ok=True)
    (a.output_root/"stage2_batch3_data_gate.json").write_text(json.dumps(result,indent=2,default=str),encoding="utf-8")
    lines=["# Stage 2 / Batch 3 — focused data gate","",f"**Status: {result['gate_status']}**","","This gate reuses Stage 0 and checks only lineage, fixed instruments, fresh feature rows and forward-target coverage. It does not modify SQLite or fit models.","","## Lineage",""]
    lines += [f"- {k}: {'PASS' if v else 'FAIL'}" for k,v in result["lineage"].items()]
    lines += ["","## Instrument coverage",""]
    lines += [f"- {iid}: usable observations={n}" for iid,n in result["instrument_usable_counts"].items()]
    lines += ["","## Relation coverage",""]
    lines += [f"- {rid}: {v}" for rid,v in result["coverage"].items()]
    lines += ["","## Decision","",f"- Decision calendar rows: {result['decision_dates_n']}",
              "- PASS is a technical data readiness gate only, not a model result or hypothesis verdict.",""]
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text("\n".join(lines),encoding="utf-8")
    print(f"Gate {result['gate_status']}: {a.report}")


if __name__=="__main__":
    main()
