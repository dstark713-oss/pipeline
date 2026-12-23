from __future__ import annotations

import argparse
import json
import os
import sqlite3
import tempfile
from datetime import datetime, timezone
from pathlib import Path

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
            conn.execute("CREATE INDEX idx_features_origin ON features(target_id, stream, decision_date)")
            conn.execute("CREATE INDEX idx_labels_cell_origin ON labels(target_id, stream, horizon, decision_date)")
            conn.commit()
        finally:
            conn.close()
        os.replace(tmp, path)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise


def _render_report(metadata: dict, features: pd.DataFrame, labels: pd.DataFrame) -> str:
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
        complete = subset[list(names)].notna().all(axis=1)
        lines.append(f"| {target} | {stream} | H{horizon} | {', '.join(names)} | {int(complete.sum()):,} |")
    lines.extend(["", "## Label support", "",
        "| Target | Stream | Horizon | Valid labels | Positive | Negative | Zero sums | Insufficient future |",
        "|---|---|---:|---:|---:|---:|---:|---:|"])
    for (target, stream, horizon), group in labels.groupby(["target_id", "stream", "horizon"], sort=True):
        valid = group.loc[group["label_status"].eq("OK")]
        lines.append(
            f"| {target} | {stream} | H{horizon} | {len(valid):,} "
            f"| {int((valid['label'] == 1).sum()):,} | {int((valid['label'] == 0).sum()):,} "
            f"| {int(group['label_status'].eq('ZERO_FORWARD_SUM').sum()):,} "
            f"| {int(group['label_status'].eq('INSUFFICIENT_FUTURE_SUPPORT').sum()):,} |"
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
        "- Component features are computed from completed observations available at the origin only.",
        "- Missing, non-OK or discontinuous component rows reset rolling feature history; windows are never shortened or bridged.",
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
