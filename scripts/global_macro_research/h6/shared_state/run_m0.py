from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from .availability import availability_summary
from .coordinates import build_raw_coordinate_panel
from .data import DEFAULT_DB, DEFAULT_DECISION_DB, ROOT, load_inputs

DEFAULT_OUTPUT = ROOT / "data" / "gm_dataset" / "h6_shared_state"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_shared_market_state_report.md"


def run(
    processed_path: Path = DEFAULT_DB,
    decision_path: Path = DEFAULT_DECISION_DB,
    output_dir: Path = DEFAULT_OUTPUT,
    report_path: Path = DEFAULT_REPORT,
) -> dict:
    inputs = load_inputs(processed_path, decision_path)
    raw = build_raw_coordinate_panel(inputs)
    availability = availability_summary(raw)

    output_dir.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path = output_dir / "m0_raw_coordinates.csv"
    availability_path = output_dir / "m0_availability.csv"
    metadata_path = output_dir / "m0_run_metadata.json"

    raw.to_csv(raw_path, index=False)
    availability.to_csv(availability_path, index=False)

    metadata = {
        "stage": "M0",
        "status": "OBSERVABLE_BASELINE_BUILT",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "processing_version": inputs.processed_metadata.get("processing_version"),
        "source_inventory_fingerprint": inputs.processed_metadata.get("source_inventory_fingerprint"),
        "sample_upper_bound_inclusive": inputs.processed_metadata.get("sample_upper_bound_inclusive"),
        "decision_timestamp_rule": inputs.decision_metadata.get("decision_timestamp_rule"),
        "decision_dates": int(len(raw)),
        "raw_coordinate_columns": int(len(raw.columns) - 1),
        "complete_raw_input_dates_h5": int(availability["complete_input_vector_h5"].sum()),
        "complete_raw_input_dates_h20": int(availability["complete_input_vector_h20"].sum()),
        "complete_raw_input_dates_all_windows": int(availability["complete_input_vector_all_windows"].sum()),
        "vendor_continuous_assumption": [
            "BRENT_FUT_YAHOO", "GOLD_FUT_YAHOO", "COPPER_FUT_YAHOO"
        ],
        "freshness_policy": (
            "FRESH if source observation is D-1; CALENDAR_CLOSED only when every "
            "intervening day is explicitly CLOSED_WEEKEND in the canonical panel; "
            "otherwise FRESHNESS_UNVERIFIED and excluded. No inferred holidays."
        ),
        "scaling_policy": (
            "No global scaling in M0. fit_robust_scaler accepts train rows only; "
            "median/IQR are applied later within each outer fold."
        ),
        "files": [str(raw_path), str(availability_path)],
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    block_columns = [c for c in availability.columns if c.startswith("available_blocks_")]
    report = [
        "# H6 Shared Market State — M0 Observable Baseline",
        "",
        f"- Generated UTC: {metadata['generated_at_utc']}",
        f"- Decision dates: {len(raw):,}",
        f"- Raw coordinate columns: {metadata['raw_coordinate_columns']:,}",
        f"- Complete raw input dates H5: {metadata['complete_raw_input_dates_h5']:,}",
        f"- Complete raw input dates H20: {metadata['complete_raw_input_dates_h20']:,}",
        f"- Complete raw input dates across all target windows (strict diagnostic): {metadata['complete_raw_input_dates_all_windows']:,}",
        f"- Processed version: {metadata['processing_version']}",
        f"- Decision rule: {metadata['decision_timestamp_rule']}",
        "",
        "## Coverage by market blocks",
        "",
    ]
    for column in block_columns:
        window = column.rsplit("h", 1)[-1]
        report.append(f"- H{window}: mean {availability[column].mean():.3f} of 8 blocks available.")
    report += [
        "",
        "## Coordinate coverage by instrument",
        "",
        "| Instrument | Fresh / closed | Unverified | No prior | Other freshness | H5 OK | H5 short history | H5 continuity gap | H5 other | H20 OK | H20 short history | H20 continuity gap | H20 other |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    from .data import TARGET_IDS, MACRO_IDS
    for iid in TARGET_IDS + MACRO_IDS:
        freshness = raw[f"{iid}__freshness"].value_counts(dropna=False)
        fresh_count = int(freshness.get("FRESH", 0) + freshness.get("CALENDAR_CLOSED", 0))
        unverified_count = int(freshness.get("FRESHNESS_UNVERIFIED", 0))
        no_prior_count = int(freshness.get("NO_PRIOR_USABLE_OBSERVATION", 0))
        other_freshness_count = len(raw) - fresh_count - unverified_count - no_prior_count

        def status_count(window: int, status: str) -> int:
            return int((raw[f"{iid}__h{window}__status"] == status).sum())

        h5_ok = status_count(5, "OK")
        h5_short = status_count(5, "INSUFFICIENT_HISTORY")
        h5_gap = status_count(5, "CONTINUITY_BREAK")
        h5_other = len(raw) - h5_ok - h5_short - h5_gap
        h20_ok = status_count(20, "OK")
        h20_short = status_count(20, "INSUFFICIENT_HISTORY")
        h20_gap = status_count(20, "CONTINUITY_BREAK")
        h20_other = len(raw) - h20_ok - h20_short - h20_gap
        report.append(
            f"| {iid} | {fresh_count:,} | {unverified_count:,} | "
            f"{no_prior_count:,} | {other_freshness_count:,} | {h5_ok:,} | {h5_short:,} | {h5_gap:,} | "
            f"{h5_other:,} | {h20_ok:,} | {h20_short:,} | {h20_gap:,} | {h20_other:,} |"
        )
    report += [
        "",
        "Coverage counts are raw non-missing coordinates; they do not imply model eligibility.",
        "",
        "## Freshness and provenance",
        "",
        "Freshness uses only the canonical decision-panel calendar. A stale input is admitted "
        "only when every intervening date is explicitly marked CLOSED_WEEKEND. Unknown weekday "
        "closures and missing calendar evidence are FRESHNESS_UNVERIFIED and are not imputed. "
        "The H5/H20 complete-vector counts require all ten target coordinates at that horizon "
        "plus all macro context coordinates; the all-window count is a deliberately strict diagnostic.",
        "",
        "Brent, Gold and Copper retain VENDOR_CONTINUOUS_ASSUMPTION. Their values are not "
        "interpreted as verified same-contract futures returns.",
        "",
        "BTC/ETH Friday-to-Sunday log returns are retained as separate auxiliary coordinates "
        "and are not silently merged into ordinary daily cumulative windows.",
        "",
        "## Scaling and downstream use",
        "",
        "M0 writes raw PIT coordinates only. No full-sample median/IQR scaling is performed. "
        "The train-only scaler in coordinates.py must be fitted separately inside each outer fold.",
        "",
        "No PCA, GMM, HMM, inference, OOS model fit or Selector promotion is performed.",
        "",
    ]
    report_path.write_text("\n".join(report), encoding="utf-8")
    return {
        "raw_path": raw_path,
        "availability_path": availability_path,
        "metadata_path": metadata_path,
        "report_path": report_path,
        "metadata": metadata,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build H6 M0 observable baseline")
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    result = run(args.processed_db, args.decision_db, args.output_dir, args.report)
    print(f"M0 complete: {result['metadata']['decision_dates']} decision dates")
    print(f"Raw coordinates: {result['raw_path']}")
    print(f"Availability: {result['availability_path']}")
    print(f"Report: {result['report_path']}")


if __name__ == "__main__":
    main()
