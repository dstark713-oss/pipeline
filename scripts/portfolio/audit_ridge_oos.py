from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "data" / "interim" / "stock_picking" / "models"
PREDICTIONS_PATH = MODEL_DIR / "combined_model_predictions.parquet"
METADATA_PATH = MODEL_DIR / "run_metadata.json"
SPLIT_DIR = ROOT / "data" / "interim" / "stock_picking" / "splits"
FOLD_WINDOWS_PATH = SPLIT_DIR / "fold_windows.parquet"
SESSION_MANIFEST_PATH = SPLIT_DIR / "session_manifest.parquet"
FEATURES_PATH = ROOT / "data" / "interim" / "stock_picking" / "features" / "level1_features.parquet"
REPORT_PATH = ROOT / "docs" / "portfolio_management" / "ridge_oos_audit_2026-12-08.md"

FOLDS = ("wf1", "wf2", "wf3", "wf4")
KEY = ["formation_date", "secid", "fold_id", "horizon", "target", "algorithm"]


def load_if_present(path: Path):
    return pd.read_parquet(path) if path.exists() else None


def run() -> tuple[str, int]:
    lines = [
        "# Historical Ridge OOS prediction audit — 2026-12-08",
        "",
        f"- Audit timestamp UTC: {datetime.now(timezone.utc).isoformat()}",
        f"- Prediction artifact: {PREDICTIONS_PATH.relative_to(ROOT)}",
        "- Scope: Target B, H20, Ridge, walk-forward folds wf1–wf4.",
        "- final_lockbox is excluded. No training or model modification is performed.",
        "- This is an artifact audit, not the 1A hypothesis test.",
        "",
    ]
    errors: list[str] = []
    warnings: list[str] = []

    if not PREDICTIONS_PATH.exists():
        lines += [
            "## Verdict",
            "",
            "**MISSING: the local security-level Stage 4 prediction artifact was not found.**",
            "",
            "No prediction generation was started. Inspect existing Stage 1–3 inputs, then decide whether to regenerate Stage 4 predictions or use the existing walk-forward history through wf4 (expected end: 2024-10-10). Do not use final_lockbox as OOS evidence.",
            "",
            "## Supporting local artifacts",
            "",
        ]
        for path in (METADATA_PATH, FOLD_WINDOWS_PATH, SESSION_MANIFEST_PATH, FEATURES_PATH):
            lines.append(f"- {path.relative_to(ROOT)}: {'present' if path.exists() else 'missing'}")
        lines += ["", "1A cannot proceed until valid per-security OOS Ridge predictions are available."]
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        report = "\n".join(lines) + "\n"
        REPORT_PATH.write_text(report, encoding="utf-8")
        return report, 2

    predictions = pd.read_parquet(PREDICTIONS_PATH)
    required = set(KEY + ["fold_type", "target_value", "prediction"])
    missing = sorted(required - set(predictions.columns))
    lines += [
        "## Artifact inventory",
        "",
        f"- File size: {PREDICTIONS_PATH.stat().st_size:,} bytes",
        f"- Total rows: {len(predictions):,}",
        f"- Columns: {', '.join(map(str, predictions.columns))}",
        "",
    ]
    if missing:
        errors.append("Missing required columns: " + ", ".join(missing))
        lines += ["## Verdict", "", "**INVALID: prediction schema is incomplete.**", ""]
        lines += [f"- {error}" for error in errors]
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        report = "\n".join(lines) + "\n"
        REPORT_PATH.write_text(report, encoding="utf-8")
        return report, 3

    if METADATA_PATH.exists():
        try:
            metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
            lines += [
                "### Stage 4 metadata",
                "",
                f"- Created at UTC: {metadata.get('created_at_utc', 'not recorded')}",
                f"- Recorded prediction rows: {metadata.get('combined_prediction_rows', 'not recorded')}",
                f"- Recorded folds: {metadata.get('folds', 'not recorded')}",
                "",
            ]
            if metadata.get("combined_prediction_rows") is not None:
                if int(metadata["combined_prediction_rows"]) != len(predictions):
                    errors.append("Metadata prediction-row count differs from Parquet row count.")
        except Exception as exc:
            warnings.append(f"Could not parse Stage 4 metadata: {exc}")
    else:
        warnings.append("Stage 4 run_metadata.json is missing.")

    data = predictions.copy()
    data["formation_date"] = pd.to_datetime(data["formation_date"], errors="coerce")
    data["secid"] = data["secid"].astype(str).str.upper().str.strip()
    data["fold_id"] = data["fold_id"].astype(str)
    data["algorithm"] = data["algorithm"].astype(str).str.lower()
    data["target"] = data["target"].astype(str).str.upper()
    data["horizon"] = pd.to_numeric(data["horizon"], errors="coerce")
    data["prediction"] = pd.to_numeric(data["prediction"], errors="coerce")
    data["target_value"] = pd.to_numeric(data["target_value"], errors="coerce")

    scope = data[
        data["fold_id"].isin(FOLDS)
        & data["algorithm"].eq("ridge")
        & data["target"].eq("B")
        & data["horizon"].eq(20)
    ].copy()

    if scope.empty:
        errors.append("No rows found for Ridge / Target B / H20 / wf1–wf4.")
    invalid_dates = int(scope["formation_date"].isna().sum())
    invalid_predictions = int((~np.isfinite(scope["prediction"].to_numpy(dtype="float64"))).sum())
    invalid_targets = int((~np.isfinite(scope["target_value"].to_numpy(dtype="float64"))).sum())
    invalid_secid = int(scope["secid"].isin(["", "NAN", "NONE"]).sum())
    scope.loc[~np.isfinite(scope["prediction"].to_numpy(dtype="float64")), "prediction"] = float("nan")
    scope.loc[~np.isfinite(scope["target_value"].to_numpy(dtype="float64")), "target_value"] = float("nan")
    duplicate_keys = int(scope.duplicated(KEY).sum())
    if invalid_dates:
        errors.append(f"Invalid formation dates: {invalid_dates:,}.")
    if invalid_secid:
        errors.append(f"Blank/invalid SECID values: {invalid_secid:,}.")
    if invalid_predictions:
        errors.append(f"Missing/non-finite prediction values: {invalid_predictions:,}.")
    if duplicate_keys:
        errors.append(f"Duplicate prediction keys: {duplicate_keys:,}.")
    if invalid_targets:
        warnings.append(f"Missing target values: {invalid_targets:,}; these are outcomes, not prediction inputs.")

    bad_fold_type = sorted(scope.loc[~scope["fold_type"].astype(str).eq("walk_forward"), "fold_type"].astype(str).unique().tolist())
    if bad_fold_type:
        errors.append("Unexpected fold_type in walk-forward slice: " + ", ".join(bad_fold_type))
    observed_folds = sorted(scope["fold_id"].dropna().unique().tolist())
    missing_folds = sorted(set(FOLDS) - set(observed_folds))
    if missing_folds:
        errors.append("Missing walk-forward folds: " + ", ".join(missing_folds))

    grouped = (
        scope.groupby("fold_id")
        .agg(
            rows=("prediction", "size"),
            dates=("formation_date", "nunique"),
            securities=("secid", "nunique"),
            first_date=("formation_date", "min"),
            last_date=("formation_date", "max"),
            valid_predictions=("prediction", "count"),
            valid_targets=("target_value", "count"),
        )
        .reset_index()
        .sort_values("fold_id")
    )
    lines += [
        "## Scoped Ridge H20 OOS rows",
        "",
        f"- Rows: {len(scope):,}",
        f"- Unique formation dates: {scope['formation_date'].nunique():,}",
        f"- Unique securities: {scope['secid'].nunique():,}",
        f"- Date range: {scope['formation_date'].min()} to {scope['formation_date'].max()}",
        f"- Folds present: {observed_folds}",
        f"- Duplicate prediction keys: {duplicate_keys:,}",
        "",
        "| Fold | Rows | Dates | Securities | First date | Last date | Valid predictions | Valid targets |",
        "|---|---:|---:|---:|---|---|---:|---:|",
    ]
    for row in grouped.itertuples(index=False):
        first = row.first_date.date() if pd.notna(row.first_date) else "NA"
        last = row.last_date.date() if pd.notna(row.last_date) else "NA"
        lines.append(
            f"| {row.fold_id} | {row.rows:,} | {row.dates:,} | {row.securities:,} | "
            f"{first} | {last} | {row.valid_predictions:,} | {row.valid_targets:,} |"
        )
    lines.append("")

    # Check every prediction date against its frozen Stage 3 H20 test window.
    windows = load_if_present(FOLD_WINDOWS_PATH)
    manifest = load_if_present(SESSION_MANIFEST_PATH)
    if windows is None or manifest is None:
        warnings.append("Fold windows or session manifest missing; date-boundary check was not completed.")
    else:
        req_w = {"fold_id", "horizon", "test_start_index", "test_end_index_exclusive"}
        req_m = {"session_index", "session_date"}
        if req_w - set(windows.columns) or req_m - set(manifest.columns):
            warnings.append("Fold-window/session-manifest schema does not support date-boundary validation.")
        else:
            w = windows[
                windows["fold_id"].astype(str).isin(FOLDS)
                & pd.to_numeric(windows["horizon"], errors="coerce").eq(20)
            ]
            m = manifest[["session_index", "session_date"]].copy()
            m["session_date"] = pd.to_datetime(m["session_date"], errors="coerce")
            date_to_index = m.dropna().drop_duplicates("session_date").set_index("session_date")["session_index"]
            scope["_session_index"] = scope["formation_date"].map(date_to_index)
            outside = 0
            for row in w.itertuples(index=False):
                part = scope[scope["fold_id"].eq(str(row.fold_id))]
                outside += int(part["_session_index"].isna().sum())
                outside += int((
                    (part["_session_index"] < int(row.test_start_index))
                    | (part["_session_index"] >= int(row.test_end_index_exclusive))
                ).sum())
            if len(w) != len(FOLDS):
                warnings.append(f"Expected four H20 fold-window records; found {len(w)}.")
            if outside:
                errors.append(f"Prediction dates outside their declared test windows or absent from manifest: {outside:,}.")
            lines += [
                "## Frozen temporal-window validation",
                "",
                f"- H20 fold-window records: {len(w)}",
                f"- Prediction rows outside declared test windows / absent from manifest: {outside:,}",
                "",
            ]

    # Check whether the Stage 2 frozen RS rank can be joined to every Ridge row.
    features = load_if_present(FEATURES_PATH)
    if features is None:
        warnings.append("Stage 2 feature artifact missing; RS join compatibility was not checked.")
    else:
        req_f = {"formation_date", "secid", "reference_rs_240_60_rank"}
        if req_f - set(features.columns):
            warnings.append("Stage 2 features lack the required historical RS join columns.")
        else:
            f = features[["formation_date", "secid", "reference_rs_240_60_rank"]].copy()
            f["formation_date"] = pd.to_datetime(f["formation_date"], errors="coerce")
            f["secid"] = f["secid"].astype(str).str.upper().str.strip()
            duplicate_features = int(f.duplicated(["formation_date", "secid"]).sum())
            joined = scope[["formation_date", "secid"]].merge(
                f, on=["formation_date", "secid"], how="left", validate="many_to_one"
            )
            missing_rs = int(joined["reference_rs_240_60_rank"].isna().sum())
            if duplicate_features:
                errors.append(f"Duplicate Stage 2 feature date/SECID keys: {duplicate_features:,}.")
            if missing_rs:
                warnings.append(f"Prediction rows without an exact-date historical RS rank: {missing_rs:,}.")
            lines += [
                "## Historical RS join compatibility",
                "",
                f"- Feature rows: {len(f):,}",
                f"- Duplicate feature date/SECID keys: {duplicate_features:,}",
                f"- Ridge rows missing an exact-date RS rank: {missing_rs:,} / {len(scope):,}",
                "",
            ]

    lockbox_rows = int(data[
        data["fold_id"].eq("final_lockbox")
        & data["algorithm"].eq("ridge")
        & data["target"].eq("B")
        & data["horizon"].eq(20)
    ].shape[0])
    lines += [
        "## Excluded lockbox",
        "",
        f"- Ridge / Target B / H20 lockbox rows present in the artifact: {lockbox_rows:,}.",
        "- Lockbox rows are not included in the audited walk-forward sample.",
        "",
        "## Warnings",
        "",
    ]
    lines += [f"- {item}" for item in warnings] if warnings else ["- None."]
    lines += ["", "## Errors", ""]
    lines += [f"- {item}" for item in errors] if errors else ["- None."]

    verdict = "PASS" if not errors else ("INCOMPLETE" if missing_folds else "FAIL")
    lines += [
        "",
        "## Verdict",
        "",
        f"**{verdict}**",
        "",
        "This verdict covers artifact integrity, walk-forward fold coverage, temporal-window alignment and RS join availability only. It does not establish incremental predictive value for the 1A hypothesis.",
        "",
        "## Reproduction",
        "",
        "Run from the repository root:",
        "",
        "    python scripts/portfolio/audit_ridge_oos.py",
        "",
        "Commit this Markdown report only. Keep machine Parquet/JSON artifacts local and ignored.",
    ]

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    report = "\n".join(lines) + "\n"
    REPORT_PATH.write_text(report, encoding="utf-8")
    return report, 0 if verdict == "PASS" else (2 if verdict == "INCOMPLETE" else 3)


def main() -> None:
    report, code = run()
    print(report)
    raise SystemExit(code)


if __name__ == "__main__":
    main()
