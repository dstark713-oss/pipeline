from __future__ import annotations

import argparse
import json
import os
import sqlite3
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .config import (
    DEFAULT_DECISION_DB, DEFAULT_OUTPUT_DB, DEFAULT_PROCESSED_DB,
    DEFAULT_REPORT, FACTOR_IDS, MAX_CONDITION_NUMBER, MIN_OLS_HISTORY,
    TARGET_IDS,
)
from .decomposition import expanding_ols_decomposition
from .inputs import load_inputs
from .panel import align_common_intervals
from .validation import validate_real_data_ols


def _write_sqlite(
    output_path: Path,
    processed_metadata: dict,
    decision_metadata: dict,
    input_fingerprint: str,
    results: list[pd.DataFrame],
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(
        prefix=output_path.stem + "_", suffix=".tmp", dir=output_path.parent
    )
    os.close(fd)
    temp_path = Path(temp_name)
    try:
        conn = sqlite3.connect(temp_path)
        try:
            conn.execute("""
                CREATE TABLE metadata (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            """)
            metadata = {
                "created_at_utc": datetime.now(timezone.utc).isoformat(),
                "input_fingerprint": input_fingerprint,
                "processing_version": processed_metadata.get("processing_version", ""),
                "source_inventory_fingerprint": processed_metadata.get(
                    "source_inventory_fingerprint", ""
                ),
                "decision_panel_source_processing_version": decision_metadata.get(
                    "source_processing_version", ""
                ),
                "min_ols_history": str(MIN_OLS_HISTORY),
                "max_condition_number": str(MAX_CONDITION_NUMBER),
                "factor_ids": json.dumps(FACTOR_IDS),
                "target_ids": json.dumps(TARGET_IDS),
                "estimator": "EXPANDING_OLS_STRICTLY_PRIOR",
                "component_definition": (
                    "FACTOR=sum(beta_j*x_j); RESIDUAL=target_return-FACTOR; "
                    "intercept is estimated and belongs to RESIDUAL"
                ),
            }
            conn.executemany("INSERT INTO metadata VALUES (?, ?)", metadata.items())
            for result in results:
                result.to_sql("components", conn, if_exists="append", index=False)
            conn.execute("""
                CREATE INDEX idx_components_target_interval
                ON components(target_id, interval_end_date, interval_start_date)
            """)
            conn.commit()
        finally:
            conn.close()
        os.replace(temp_path, output_path)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise


def _render_report(
    processed_metadata: dict,
    decision_metadata: dict,
    input_fingerprint: str,
    diagnostics: dict[str, dict],
    results: list[pd.DataFrame],
    ols_validation: dict[str, list[dict]],
) -> str:
    lines = [
        "# C9.1 — Component Construction Report",
        "",
        f"- Generated UTC: {datetime.now(timezone.utc).isoformat()}",
        f"- Input fingerprint: {input_fingerprint}",
        f"- Processed version: {processed_metadata.get('processing_version')}",
        f"- Decision panel source version: {decision_metadata.get('source_processing_version')}",
        f"- OLS minimum prior history: {MIN_OLS_HISTORY}",
        f"- Maximum standardized-design condition number: {MAX_CONDITION_NUMBER:g}",
        "- Estimator: expanding OLS; current interval excluded from its own estimation history.",
        "- FACTOR excludes the intercept; RESIDUAL includes intercept and regression error.",
        "",
        "## Construction coverage",
        "",
        "Coverage denominator is the number of unique eligible target intervals, not all factor/target interval keys.",
        "",
        "| Target | Eligible target intervals | Matched common intervals | Unmatched target intervals | Match rate | Invalid target rows | Removed stale common duplicates |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for target, diag in diagnostics.items():
        lines.append(
            f"| {target} | {diag['target_unique_eligible_intervals']:,} "
            f"| {diag['matched_target_intervals']:,} "
            f"| {diag['unmatched_target_intervals']:,} "
            f"| {diag['target_interval_match_rate']:.2%} "
            f"| {diag['invalid_target_rows']:,} "
            f"| {diag.get('duplicate_stale_interval_groups_removed', 0):,} |"
        )
        lines.append("")
        lines.append(
            f"Target rows: raw={diag['target_raw_rows']:,}; "
            f"eligible={diag['target_eligible_rows']:,}; "
            f"decision/interval groups={diag['target_decision_interval_groups']:,}; "
            f"decision groups missing any factor={diag['target_decision_groups_missing_any_factor']:,}."
        )
        missing = diag["target_decision_groups_missing_factor"]
        lines.append(
            "Target decision groups missing factor: "
            + ", ".join(f"{iid}={count:,}" for iid, count in missing.items())
            + "."
        )
        exclusion_reasons = diag["target_row_exclusion_reasons_nonexclusive"]
        lines.append(
            "Target-row exclusion reasons (non-exclusive counts): "
            + ", ".join(
                f"{reason}={count:,}"
                for reason, count in exclusion_reasons.items()
            )
            + "."
        )
        lines.append("Raw feature rows: " + ", ".join(
            f"{iid}={count:,}" for iid, count in sorted(diag["raw_feature_rows"].items())
        ))
        lines.append("Eligible feature rows: " + ", ".join(
            f"{iid}={count:,}" for iid, count in sorted(diag["eligible_rows"].items())
        ))
        lines.append("")

    lines.extend([
        "## Real-data OLS equivalence validation",
        "",
        "Selected first, middle and last successful intervals for each target were independently refit with direct numpy.linalg.lstsq using only prior aligned observations. Coefficients, intercept, standardized-design condition number, FACTOR and RESIDUAL are compared.",
        "",
        "| Target | Decision date | Interval end | Prior observations | Direct rank | Direct condition | Condition error | Max abs beta error | Intercept error | FACTOR error | RESIDUAL error |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for target, checks in ols_validation.items():
        for check in checks:
            errors = check["max_abs_errors"]
            lines.append(
                f"| {target} | {check['decision_date']} | {check['interval_end_date']} "
                f"| {check['training_observations']:,} | {check['direct_rank']} "
                f"| {check['direct_condition_number']:.8g} "
                f"| {errors['condition_number']:.3g} "
                f"| {errors['beta']:.3g} | {errors['intercept']:.3g} "
                f"| {errors['factor_component']:.3g} "
                f"| {errors['residual_component']:.3g} |"
            )
    lines.extend([
        "",
        "Validation tolerances: rtol=1e-7, atol=1e-10. Any failed checkpoint aborts the run before output files are replaced.",
        "",
        "## Decomposition status",
        "",
    ])
    for result in results:
        target = str(result["target_id"].iloc[0])
        counts = result["status"].value_counts().sort_index()
        first_ok = result.loc[result["status"].eq("OK"), "interval_end_date"]
        lines.extend([
            f"### {target}",
            "",
            f"- Common intervals: {len(result):,}",
            f"- First/last interval end: {result['interval_end_date'].min()} / {result['interval_end_date'].max()}",
            f"- Successfully decomposed: {int(result['status'].eq('OK').sum()):,}",
            f"- First decomposable interval end: {first_ok.min() if not first_ok.empty else 'NONE'}",
            "",
            "| Status | Rows |",
            "|---|---:|",
        ])
        for status, count in counts.items():
            lines.append(f"| {status} | {int(count):,} |")
        lines.append("")

    lines.extend([
        "## Interpretation limits",
        "",
        "- These are statistical components, not causal effects or trading signals.",
        "- Rows without an eligible expanding-OLS estimate are retained with an explicit construction status and no component values.",
        "- No generic EDA, feature selection, labels, model fitting or OOS evaluation is performed in C9.1.",
        "- Intervals without exact common start/end dates and decision dates across the target and all four factors are excluded rather than filled or approximated.",
        "- The target-interval match rate measures unique eligible target intervals matched by at least one complete common interval; it is not the fraction of all factor observations retained.",
    ])
    return "\n".join(lines) + "\n"


def build_components(
    processed_path: Path = DEFAULT_PROCESSED_DB,
    decision_path: Path = DEFAULT_DECISION_DB,
    output_path: Path = DEFAULT_OUTPUT_DB,
    report_path: Path = DEFAULT_REPORT,
) -> dict:
    processed_meta, decision_meta, features, fingerprint = load_inputs(
        processed_path, decision_path
    )
    diagnostics = {}
    results = []
    ols_validation = {}
    for target in TARGET_IDS:
        aligned, diag = align_common_intervals(features, target)
        diagnostics[target] = diag
        if aligned.empty:
            raise RuntimeError(f"No exact eligible common intervals available for {target}.")
        result = expanding_ols_decomposition(aligned, target)
        # Direct, independent real-data OLS checks are a hard construction gate.
        ols_validation[target] = validate_real_data_ols(
            aligned, result, target
        )
        results.append(result)

    _write_sqlite(output_path, processed_meta, decision_meta, fingerprint, results)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        _render_report(
            processed_meta, decision_meta, fingerprint,
            diagnostics, results, ols_validation,
        ),
        encoding="utf-8",
    )
    return {
        "output_db": str(output_path),
        "report": str(report_path),
        "input_fingerprint": fingerprint,
        "rows": {str(r["target_id"].iloc[0]): len(r) for r in results},
        "decomposed": {
            str(r["target_id"].iloc[0]): int(r["status"].eq("OK").sum())
            for r in results
        },
        "ols_validation_checkpoints": {
            target: len(checks) for target, checks in ols_validation.items()
        },
        "ols_validation_status": "PASS",
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build C9 expanding-OLS factor/residual components."
    )
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_PROCESSED_DB)
    parser.add_argument("--decision-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-db", type=Path, default=DEFAULT_OUTPUT_DB)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    result = build_components(
        args.processed_db, args.decision_db, args.output_db, args.report
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
