from __future__ import annotations

import argparse
import json
from contextlib import closing
from pathlib import Path

from scripts.global_macro_research.stage2_p5_common import (
    DEFAULT_PANEL, DEFAULT_PROCESSED, MIN_BLOCKS, PAIRS, REQUIRED,
    build_blocks, build_pair_intervals, load_series, metadata, readonly,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_JSON = ROOT / "data/gm_dataset/stage2_batch5/stage2_p5_data_gate.json"
DEFAULT_REPORT = ROOT / "docs/research/global_macro_trading/reports/stage2_p5_data_gate.md"


def build(processed_path: Path = DEFAULT_PROCESSED,
          panel_path: Path = DEFAULT_PANEL) -> dict:
    with closing(readonly(processed_path)) as conn:
        processed_meta = metadata(conn)
        instrument_rows = conn.execute("SELECT * FROM instruments ORDER BY instrument_id").fetchall()
        available = {r["instrument_id"] for r in instrument_rows}
        missing = sorted(set(REQUIRED) - available)
        series = {
            iid: load_series(conn, iid)
            for iid in REQUIRED if iid in available
        }

    with closing(readonly(panel_path)) as conn:
        panel_meta = metadata(conn)
        decision_dates = [
            r["decision_date"] for r in conn.execute(
                "SELECT decision_date FROM decision_points ORDER BY decision_date"
            )
        ]

    lineage = {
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
    empty = sorted(iid for iid, s in series.items() if s["usable_n"] == 0)
    checks = {
        "processed_panel_lineage": all(lineage.values()),
        "all_required_instruments_present": not missing,
        "all_required_instruments_have_usable_observations": not empty and len(series) == len(REQUIRED),
        "decision_calendar_nonempty": bool(decision_dates),
    }

    pair_results = {}
    if all(checks.values()):
        for pair_id, (left_id, right_id) in PAIRS.items():
            pair_rows, interval_meta = build_pair_intervals(
                series[left_id], series[right_id], decision_dates
            )
            blocks, block_meta = build_blocks(pair_rows, pair_id)
            pair_results[pair_id] = {
                "instruments": [left_id, right_id],
                "intervals": interval_meta,
                "blocks": block_meta,
                "pair_readiness": "READY" if len(blocks) >= MIN_BLOCKS else "INSUFFICIENT",
            }
    checks["at_least_one_pair_has_fresh_common_intervals"] = any(
        v["intervals"]["fresh_exact_common_intervals"] > 0 for v in pair_results.values()
    )
    status = "PASS" if all(checks.values()) else "BLOCKED"

    instrument_coverage = {
        iid: {
            "usable_n": s["usable_n"], "first_usable": s["first"], "last_usable": s["last"],
            "valid_within_segment_intervals": len(s["intervals"]),
        }
        for iid, s in series.items()
    }
    return {
        "gate_status": status,
        "automatic_checks": checks,
        "lineage": lineage,
        "required_instruments": list(REQUIRED),
        "missing_instruments": missing,
        "empty_instruments": empty,
        "instrument_coverage": instrument_coverage,
        "decision_calendar": {
            "n": len(decision_dates),
            "first": str(decision_dates[0]) if decision_dates else None,
            "last": str(decision_dates[-1]) if decision_dates else None,
            "availability_rule": "For each return interval, use the earliest decision_date strictly after interval_end at 00:05 UTC; interval is eligible only when age <= 3 calendar days.",
        },
        "pair_results": pair_results,
        "processed_metadata": processed_meta,
        "decision_panel_metadata": panel_meta,
        "interpretation": [
            "PASS means data lineage and structural readiness only; it is not statistical evidence or a pair-level verdict.",
            "Pair-level INSUFFICIENT means fewer than 30 valid non-overlapping 80-observation blocks after shift-eligibility and correlation checks.",
            "The gate does not run the circular-shift null or assign SURVIVED/KILLED.",
            "SQLite inputs are opened read-only.",
        ],
    }


def render_report(result: dict) -> str:
    lines = [
        "# Stage 2 / Batch 5 — P5 Data Gate", "",
        f"**Gate status: {result['gate_status']}**", "",
        "Read-only structural and lineage checks for the seven frozen P5 pairs.", "",
        "## Lineage", "",
    ]
    lines.extend(f"- {k}: {'PASS' if v else 'FAIL'}" for k, v in result["lineage"].items())
    lines += ["", "## Automatic checks", ""]
    lines.extend(f"- {k}: {'PASS' if v else 'FAIL'}" for k, v in result["automatic_checks"].items())
    lines += ["", "## Instrument coverage", ""]
    for iid in result["required_instruments"]:
        item = result["instrument_coverage"].get(iid, {})
        lines.append(
            f"- **{iid}:** usable={item.get('usable_n', 0)}, "
            f"intervals={item.get('valid_within_segment_intervals', 0)}, "
            f"range={item.get('first_usable')} to {item.get('last_usable')}"
        )
    lines += ["", "## Pair coverage", ""]
    for pair_id, item in result["pair_results"].items():
        im, bm = item["intervals"], item["blocks"]
        lines.append(
            f"- **{pair_id} ({item['pair_readiness']}):** "
            f"exact common={im['exact_common_intervals_before_freshness']}, "
            f"fresh common={im['fresh_exact_common_intervals']}, "
            f"segments={im['continuous_segments']}, "
            f"shift-eligible valid blocks={bm['valid_blocks']}, "
            f"blocks rejected by feature/target availability order={bm['blocks_rejected_target_not_future_at_feature_availability']}, "
            f"short segments excluded={bm['segments_excluded_shift_too_short']}, "
            f"stale intervals excluded={im['freshness_exclusions']['stale_at_decision']}, "
            f"intervals without a later decision={im['freshness_exclusions']['no_later_decision']}."
        )
    lines += [
        "", "## Decision", "",
        "- PASS means the experiment may proceed to the P5 runner after lineage validation.",
        "- Pair-level INSUFFICIENT is retained as a result state; it is not silently dropped.",
        "- The experiment performs the mandatory circular-shift falsification and Holm correction.",
        "- No model, trading rule, portfolio metric, or Selector integration is included.", "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="P5 read-only data readiness gate")
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_PROCESSED)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_PANEL)
    parser.add_argument("--json", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    result = build(args.processed_db, args.decision_panel_db)
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(render_report(result), encoding="utf-8")
    print(f"P5 Data Gate: {result['gate_status']}")
    print(f"Report: {args.report}")
    print(f"JSON: {args.json}")


if __name__ == "__main__":
    main()
