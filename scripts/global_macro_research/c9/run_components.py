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
        "| Target | Complete common intervals | Removed stale duplicates | Unmatched/invalid groups |",
        "|---|---:|---:|---:|",
    ]
    for target, diag in diagnostics.items():
        lines.append(
            f"| {target} | {diag['deduplicated_common_intervals']} "
            f"| {diag.get('duplicate_stale_interval_groups_removed', 0)} "
            f"| {diag['unmatched_or_invalid_groups']} |"
        )
        lines.append("")
        lines.append("Raw feature rows: " + ", ".join(
            f"{iid}={count}" for iid, count in sorted(diag["raw_feature_rows"].items())
        ))
        lines.append("Eligible feature rows: " + ", ".join(
            f"{iid}={count}" for iid, count in sorted(diag["eligible_rows"].items())
        ))
        lines.append("")

    lines.extend(["## Decomposition status", ""])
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
        "- Intervals without exact common start/end dates across the target and all four factors are excluded rather than filled or approximated.",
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
    for target in TARGET_IDS:
        aligned, diag = align_common_intervals(features, target)
        diagnostics[target] = diag
        if aligned.empty:
            raise RuntimeError(f"No exact eligible common intervals available for {target}.")
        results.append(expanding_ols_decomposition(aligned, target))

    _write_sqlite(output_path, processed_meta, decision_meta, fingerprint, results)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        _render_report(processed_meta, decision_meta, fingerprint, diagnostics, results),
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
