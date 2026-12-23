from __future__ import annotations

import argparse
import json
import os
import sqlite3
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .config import DEFAULT_OUTPUT_DB
from .component_eda import load_component_database
from .features import FEATURE_VERSION, FEATURES_BY_CELL, build_feature_matrix
from .labels import HORIZONS, build_labels

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_FEATURE_DB = ROOT / "data" / "gm_dataset" / "c9" / "features" / "c9_features_labels.sqlite"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "c9" / "label_support_report.md"


def _write_database(path: Path, metadata: dict, features: pd.DataFrame, labels: pd.DataFrame) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=path.stem + "_", suffix=".tmp", dir=path.parent)
    os.close(fd)
    tmp = Path(temp_name)
    try:
        conn = sqlite3.connect(tmp)
        try:
            conn.execute("CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
            conn.executemany("INSERT INTO metadata VALUES (?, ?)", metadata.items())
            features.to_sql("features", conn, index=False)
            labels.to_sql("labels", conn, index=False)
            alignment_rows = [
                {"target_id": target, "stream": stream, "horizon": horizon, **counts}
                for (target, stream, horizon), counts
                in _support_alignment(features, labels).items()
            ]
            pd.DataFrame(alignment_rows).to_sql(
                "support_alignment", conn, index=False
            )
            conn.execute("CREATE INDEX idx_features_origin ON features(target_id, stream, decision_date)")
            conn.execute("CREATE INDEX idx_labels_cell_origin ON labels(target_id, stream, horizon, decision_date)")
            conn.commit()
        finally:
            conn.close()
        os.replace(tmp, path)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise


def _support_alignment(
    features: pd.DataFrame, labels: pd.DataFrame
) -> dict[tuple[str, str, int], dict[str, int]]:
    """Count exact feature/label origin intersections for each frozen cell."""
    output: dict[tuple[str, str, int], dict[str, int]] = {}
    for (target, stream, horizon), names in FEATURES_BY_CELL.items():
        feature_rows = features.loc[
            features["target_id"].eq(target) & features["stream"].eq(stream)
        ].copy()
        feature_values = feature_rows.loc[:, list(names)].to_numpy(dtype=np.float64)
        feature_complete = np.isfinite(feature_values).all(axis=1)
        feature_keys = feature_rows.loc[
            feature_complete, ["decision_date", "interval_end_date"]
        ].rename(columns={"interval_end_date": "origin_interval_end_date"})
        label_rows = labels.loc[
            labels["target_id"].eq(target)
            & labels["stream"].eq(stream)
            & labels["horizon"].eq(horizon)
        ]
        valid_labels = label_rows.loc[
            label_rows["label_status"].eq("OK"),
            ["decision_date", "origin_interval_end_date"],
        ]
        if feature_keys.duplicated().any():
            raise ValueError(
                f"Duplicate complete feature origins for {target}/{stream}/H{horizon}."
            )
        if valid_labels.duplicated().any():
            raise ValueError(
                f"Duplicate valid label origins for {target}/{stream}/H{horizon}."
            )
        matched = feature_keys.merge(
            valid_labels,
            on=["decision_date", "origin_interval_end_date"],
            how="inner",
            validate="one_to_one",
        )
        output[(target, stream, horizon)] = {
            "complete_feature_origins": int(len(feature_keys)),
            "valid_label_origins": int(len(valid_labels)),
            "matched_origins": int(len(matched)),
            "feature_only_origins": int(len(feature_keys) - len(matched)),
            "label_only_origins": int(len(valid_labels) - len(matched)),
        }
    return output


def _render_report(metadata: dict, features: pd.DataFrame, labels: pd.DataFrame) -> str:
    alignment = _support_alignment(features, labels)
    lines = [
        "# C9.3 — Frozen Feature, Label and Support Report", "",
        f"- Generated UTC: {datetime.now(timezone.utc).isoformat()}",
        f"- Source component input fingerprint: {metadata.get('source_input_fingerprint', 'UNKNOWN')}",
        f"- Frozen feature version: {FEATURE_VERSION}",
        "- Feature search / selection / retuning: PROHIBITED",
        "- OOS model fitting: NOT PERFORMED",
        "", "## Frozen feature matrix", "",
        "| Target | Stream | Horizon | Frozen features | Complete rows |",
        "|---|---|---:|---|---:|",
    ]
    for (target, stream, horizon), names in FEATURES_BY_CELL.items():
        subset = features.loc[features["target_id"].eq(target) & features["stream"].eq(stream)]
        complete = np.isfinite(subset[list(names)].to_numpy(dtype=np.float64)).all(axis=1)
        lines.append(f"| {target} | {stream} | H{horizon} | {', '.join(names)} | {int(complete.sum()):,} |")
    lines.extend(["", "## Label support", "",
        "| Target | Stream | Horizon | Valid labels | Positive | Negative | Zero sums | Insufficient future | Complete features | Matched origins | Feature-only | Label-only |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for (target, stream, horizon), group in labels.groupby(["target_id", "stream", "horizon"], sort=True):
        valid = group.loc[group["label_status"].eq("OK")]
        lines.append(
            f"| {target} | {stream} | H{horizon} | {len(valid):,} "
            f"| {int((valid['label'] == 1).sum()):,} | {int((valid['label'] == 0).sum()):,} "
            f"| {int(group['label_status'].eq('ZERO_FORWARD_SUM').sum()):,} "
            f"| {int(group['label_status'].eq('INSUFFICIENT_FUTURE_SUPPORT').sum()):,} "
            f"| {alignment[(target, stream, int(horizon))]['complete_feature_origins']:,} "
            f"| {alignment[(target, stream, int(horizon))]['matched_origins']:,} "
            f"| {alignment[(target, stream, int(horizon))]['feature_only_origins']:,} "
            f"| {alignment[(target, stream, int(horizon))]['label_only_origins']:,} |"
        )
    lines.extend(["", "## Monthly support diagnostics", "",
        "Monthly counts below are descriptive support only. No fold is fitted and no feature is selected.",
        "", "| Target | Stream | Horizon | Decision month | Valid | Positive | Negative |",
        "|---|---|---:|---|---:|---:|---:|"])
    valid_labels = labels.loc[labels["label_status"].eq("OK")].copy()
    valid_labels["decision_month"] = pd.to_datetime(valid_labels["decision_date"]).dt.to_period("M").astype(str)
    for (target, stream, horizon, month), group in valid_labels.groupby(
        ["target_id", "stream", "horizon", "decision_month"], sort=True
    ):
        lines.append(
            f"| {target} | {stream} | H{horizon} | {month} | {len(group):,} "
            f"| {int((group['label'] == 1).sum()):,} | {int((group['label'] == 0).sum()):,} |"
        )
    lines.extend(["", "## Interpretation boundary", "",
        "- Labels use the next H eligible common component intervals; H is not a calendar-day count.",
        "- Label status is explicit; zero forward sums are not silently assigned to either class.",
        "- Component features use the latest completed component interval available at the origin; labels start with the first eligible interval ending on/after the decision date. Exact origin alignment is keyed by target, stream, decision date and origin interval end.",
        "- Missing, non-OK or non-finite component rows in the canonical sequence reset rolling feature history; calendar distance alone does not. Windows are never shortened or bridged across an invalid sequence row.",
        "- PIT eligibility is inherited from C9.1 canonical-panel construction: eligible feature status, approved date-based PIT status, non-negative age, source observation date equal to interval end, exact interval-length/age metadata, and decision date strictly after interval end. The C9.1 component database retains the resulting common-interval rows and source fingerprint, not the raw per-instrument PIT fields; C9.3 therefore records this upstream gate and does not claim an independent row-level PIT re-audit.",
        "- Exact feature/label intersection is reported separately from each side's marginal support. Only matched origins can enter a later model dataset.",
        "- No classifier, scaler, walk-forward fold, OOS prediction, inference or trading rule is produced in C9.3.",
        "- C9.4 requires separate explicit owner authorization after this report is reviewed.", ""])
    return "\n".join(lines)


def build_labels_and_features(
    component_db: Path = DEFAULT_OUTPUT_DB,
    output_db: Path = DEFAULT_FEATURE_DB,
    report_path: Path = DEFAULT_REPORT,
) -> dict:
    source_metadata, components = load_component_database(component_db)
    features = build_feature_matrix(components)
    labels = build_labels(components)
    metadata = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_input_fingerprint": str(source_metadata.get("input_fingerprint", "")),
        "feature_version": FEATURE_VERSION,
        "feature_set_frozen": "TRUE",
        "feature_search_allowed": "FALSE",
        "label_horizons": json.dumps(HORIZONS),
        "label_definition": "sign(sum of next H eligible common component returns)",
        "label_eligibility": "component status OK and finite component return",
        "origin_alignment_key": "target_id, stream, decision_date, origin_interval_end_date",
        "pit_audit_status": "INHERITED_FROM_C9_1; RAW_ROW_LEVEL_PIT_FIELDS_NOT_RETAINED",
        "component_database": str(component_db),
    }
    report = _render_report(metadata, features, labels)
    _write_database(output_db, metadata, features, labels)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    return {
        "output_db": str(output_db), "report": str(report_path),
        "feature_rows": int(len(features)), "label_rows": int(len(labels)),
        "source_input_fingerprint": metadata["source_input_fingerprint"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build frozen C9 features and H5/H20 labels.")
    parser.add_argument("--components", type=Path, default=DEFAULT_OUTPUT_DB)
    parser.add_argument("--output", type=Path, default=DEFAULT_FEATURE_DB)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    print(json.dumps(build_labels_and_features(args.components, args.output, args.report), indent=2))


if __name__ == "__main__":
    main()
