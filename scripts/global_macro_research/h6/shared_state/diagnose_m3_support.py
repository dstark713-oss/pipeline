from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .coordinates import build_raw_coordinate_panel
from .data import DEFAULT_DB, DEFAULT_DECISION_DB, ROOT, TARGET_IDS, load_inputs
from .h6_common import (
    build_future_targets,
    monthly_expanding_folds,
    select_profile_training_observations,
    source_anchor_timestamps,
)
from .hmm_inputs import fit_hmm_a
from .m3_walk_forward import M3_PCA_COMPONENTS, _align_factor_basis

HORIZONS = (5, 20)
PERIODS = ("pre_2020", "2020_2021", "2022_2023", "2024_onward")
PERIOD_MATURITY = {
    "pre_2020": "2020-01-01",
    "2020_2021": "2022-01-01",
    "2022_2023": "2024-01-01",
    "2024_onward": "2025-01-01",
}
DEFAULT_REPORT = (
    ROOT / "docs" / "research" / "global_macro_trading" / "reports"
    / "h6_m3_preflight_report.md"
)


def _period_label(value):
    date = pd.Timestamp(value)
    if date < pd.Timestamp("2020-01-01"):
        return "pre_2020"
    if date < pd.Timestamp("2022-01-01"):
        return "2020_2021"
    if date < pd.Timestamp("2024-01-01"):
        return "2022_2023"
    return "2024_onward"


def _fit_status(train_raw, previous_components):
    """Fit the fixed-eight-component train-only M3 PCA transform, without targets."""
    try:
        transform, train_scores = fit_hmm_a(train_raw, fixed_components=M3_PCA_COMPONENTS)
    except (ValueError, FloatingPointError, np.linalg.LinAlgError) as error:
        return {
            "status": "PCA_UNAVAILABLE",
            "reason": f"{type(error).__name__}: {error}",
            "transform": None,
            "scores": np.full((len(train_raw), 0), np.nan),
            "aligned_components": previous_components,
            "alignment": None,
        }

    current_components = np.asarray(transform.pca.components_, dtype=float)
    if previous_components is not None and previous_components.shape != current_components.shape:
        # Keep the diagnostic running, but expose the discontinuity.
        # The production M3 runner still hard-fails on this registered condition.
        return {
            "status": "FACTOR_DIMENSION_CHANGE",
            "reason": (
                f"previous={previous_components.shape[0]} components; "
                f"current={current_components.shape[0]} components"
            ),
            "transform": transform,
            "scores": train_scores,
            "aligned_components": current_components.copy(),
            "alignment": None,
        }
    _, aligned_components, alignment = _align_factor_basis(
        previous_components, current_components
    )
    return {
        "status": "FITTED",
        "reason": "",
        "transform": transform,
        "scores": train_scores,
        "aligned_components": aligned_components.copy(),
        "alignment": alignment if previous_components is not None else None,
    }


def build_m3_support_diagnostics(inputs):
    dates = inputs.decision_dates
    targets = build_future_targets(inputs)
    raw = build_raw_coordinate_panel(inputs)
    anchors = source_anchor_timestamps(inputs, dates)
    folds = monthly_expanding_folds(dates)

    fold_complete_inputs = {}
    factor_rows = []
    previous_components = None
    successful_folds = 0

    for fold in folds:
        train_raw = raw.iloc[fold.train_indices].reset_index(drop=True)
        result = _fit_status(train_raw, previous_components)
        if result["status"] in {"FITTED", "FACTOR_DIMENSION_CHANGE"}:
            previous_components = result["aligned_components"]
            complete = np.isfinite(result["scores"]).all(axis=1)
            successful_folds += 1
            alignment = result["alignment"] or {}
            factor_rows.append({
                "fold_id": fold.fold_id,
                "first_oos_date": fold.test_start,
                "status": result["status"],
                "reason": result["reason"],
                "component_count": int(result["scores"].shape[1]),
                "complete_train_factor_rows": int(complete.sum()),
                "mean_loading_cosine": alignment.get("mean_loading_cosine"),
                "minimum_principal_cosine": alignment.get("minimum_principal_cosine"),
                "alignment_status": (
                    "DIMENSION_CHANGE_NEW_BASIS"
                    if result["status"] == "FACTOR_DIMENSION_CHANGE"
                    else (
                        "ALIGNED_TO_PREVIOUS_VALID_FOLD"
                        if result["alignment"] is not None else "INITIAL_VALID_BASIS"
                    )
                ),
            })
        else:
            complete = np.zeros(len(train_raw), dtype=bool)
            factor_rows.append({
                "fold_id": fold.fold_id,
                "first_oos_date": fold.test_start,
                "status": result["status"],
                "reason": result["reason"],
                "component_count": np.nan,
                "complete_train_factor_rows": 0,
                "mean_loading_cosine": np.nan,
                "minimum_principal_cosine": np.nan,
                "alignment_status": "NOT_AVAILABLE",
            })
        fold_complete_inputs[fold.fold_id] = complete

    rows = []
    for iid in TARGET_IDS:
        for horizon in HORIZONS:
            target = f"{iid}__H{horizon}"
            frame = pd.DataFrame({
                "decision_date": targets.decision_date.astype(str),
                target: pd.to_numeric(targets[target], errors="coerce"),
                f"{target}__end_date": targets[f"{target}__end_date"],
                f"{iid}__source_anchor": anchors[iid],
            })
            for fold in folds:
                train = frame.iloc[fold.train_indices].copy()
                train["complete_model_input"] = fold_complete_inputs[fold.fold_id]
                selected = select_profile_training_observations(
                    train, iid, horizon, fold.test_start
                )
                selected = selected[selected["complete_model_input"]].copy()
                labels = selected.decision_date.map(_period_label)
                counts = labels.value_counts().to_dict()
                for period in PERIODS:
                    rows.append({
                        "fold_id": fold.fold_id,
                        "first_oos_date": fold.test_start,
                        "instrument_id": iid,
                        "horizon": horizon,
                        "period": period,
                        "purged_unique_train_targets": int(counts.get(period, 0)),
                    })

    detail = pd.DataFrame(rows)
    valid_fold_ids = [
        row["fold_id"] for row in factor_rows
        if row["status"] in {"FITTED", "FACTOR_DIMENSION_CHANGE"}
    ]
    latest_valid_fold = valid_fold_ids[-1] if valid_fold_ids else None
    latest_date = next(
        (row["first_oos_date"] for row in reversed(factor_rows) if row["status"] in {"FITTED", "FACTOR_DIMENSION_CHANGE"}),
        None,
    )

    summary_rows = []
    for (iid, horizon, period), group in detail.groupby(
        ["instrument_id", "horizon", "period"], sort=False
    ):
        maturity = PERIOD_MATURITY[period]
        mature = group[
            (group.first_oos_date >= maturity)
            & group.fold_id.isin(valid_fold_ids)
        ]["purged_unique_train_targets"]
        latest = group[group.fold_id == latest_valid_fold]
        latest_n = (
            int(latest.iloc[0]["purged_unique_train_targets"])
            if len(latest) else 0
        )
        summary_rows.append({
            "instrument_id": iid,
            "horizon": horizon,
            "period": period,
            "latest_valid_fold": latest_valid_fold,
            "latest_valid_fold_first_oos_date": latest_date,
            "latest_period_support": latest_n,
            "matured_fold_count": int(len(mature)),
            "matured_minimum": int(mature.min()) if len(mature) else 0,
            "matured_p25": float(mature.quantile(0.25)) if len(mature) else 0.0,
            "matured_median": float(mature.median()) if len(mature) else 0.0,
            "matured_p75": float(mature.quantile(0.75)) if len(mature) else 0.0,
            "matured_maximum": int(mature.max()) if len(mature) else 0,
        })
    summary = pd.DataFrame(summary_rows)
    return detail, summary, pd.DataFrame(factor_rows), {
        "decision_rows": int(len(dates)),
        "fold_count": int(len(folds)),
        "pca_valid_folds": int(successful_folds),
        "pca_unavailable_folds": int(len(folds) - successful_folds),
        "latest_valid_fold": latest_valid_fold,
        "latest_valid_fold_first_oos_date": latest_date,
    }


def _fmt(value, digits=3):
    if value is None or pd.isna(value):
        return "—"
    return f"{float(value):.{digits}f}"


def build_preflight_report(summary, factor_alignment, metadata):
    valid_adjacent = factor_alignment[
        factor_alignment.alignment_status == "ALIGNED_TO_PREVIOUS_VALID_FOLD"
    ]
    dimension_changes = factor_alignment[
        factor_alignment.status == "FACTOR_DIMENSION_CHANGE"
    ]
    dimension_change_detail = "; ".join(
        f"{row.fold_id} ({row.reason})"
        for row in dimension_changes.itertuples()
    ) or "none"
    lines = [
        "# H6 M3 — pre-OOS support and factor-stability preflight",
        "",
        f"- Generated UTC: {metadata['generated_utc']}",
        f"- Canonical decision rows: {metadata['decision_rows']}",
        f"- Monthly expanding folds: {metadata['fold_count']}",
        f"- Folds with valid train-only PCA: {metadata['pca_valid_folds']}",
        f"- Folds without enough complete M0 rows for PCA: {metadata['pca_unavailable_folds']}",
        f"- Latest valid PCA fold: {metadata['latest_valid_fold']} "
        f"(first OOS date: {metadata['latest_valid_fold_first_oos_date']})",
        "",
        "## PCA fold diagnostics",
        "",
        "| Fold | First OOS date | Status | Components | Complete train rows | Min principal cosine | Alignment |",
        "|---|---|---|---:|---:|---:|---|",
    ]
    for row in factor_alignment.to_dict("records"):
        component_count = "—" if pd.isna(row["component_count"]) else int(row["component_count"])
        lines.append(
            f"| {row['fold_id']} | {row['first_oos_date']} | {row['status']} | "
            f"{component_count} | {row['complete_train_factor_rows']} | "
            f"{_fmt(row['minimum_principal_cosine'])} | {row['alignment_status']} |"
        )
    lines += [
        "",
        "## Adjacent valid-fold factor subspace continuity",
        "",
        f"- PCA factor-dimension changes: {len(dimension_changes)}",
        f"- First dimension-change fold: {dimension_changes.iloc[0]['fold_id'] if len(dimension_changes) else 'none'}",
        f"- Dimension-change detail: {dimension_change_detail}",
        "",
        "M3 now fixes PCA at eight components in every valid fold; folds with fewer than eight "
        "complete training rows are unavailable rather than fitted at a smaller dimension. "
        "HMM-A retains its original 90%-variance rule.",
        "",
        f"- Valid adjacent-fold comparisons: {len(valid_adjacent)}",
        f"- Minimum principal cosine: {_fmt(valid_adjacent.minimum_principal_cosine.min()) if len(valid_adjacent) else '—'}",
        f"- 25th percentile: {_fmt(valid_adjacent.minimum_principal_cosine.quantile(0.25)) if len(valid_adjacent) else '—'}",
        f"- Median: {_fmt(valid_adjacent.minimum_principal_cosine.median()) if len(valid_adjacent) else '—'}",
        f"- 75th percentile: {_fmt(valid_adjacent.minimum_principal_cosine.quantile(0.75)) if len(valid_adjacent) else '—'}",
        "",
        "The first valid PCA basis establishes the reference and is not counted as an adjacent-fold comparison. "
        "A fold where PCA cannot be estimated is recorded as unavailable and does not reset the previous valid basis.",
        "",
        "## Purged training support by instrument, horizon and historical period",
        "",
        "Counts are unique target observations after target-end purging, source-anchor deduplication, "
        "and complete M0/PCA input filtering. The latest column uses the latest fold with a valid PCA fit. "
        "Matured-fold distribution excludes folds before the registered period maturity date.",
        "",
        "| Instrument | Horizon | Period | Latest support | Matured folds | Min | P25 | Median | P75 | Max |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in summary.sort_values(["instrument_id", "horizon", "period"]).to_dict("records"):
        lines.append(
            f"| {row['instrument_id']} | H{row['horizon']} | {row['period']} | "
            f"{row['latest_period_support']} | {row['matured_fold_count']} | "
            f"{row['matured_minimum']} | {_fmt(row['matured_p25'], 1)} | "
            f"{_fmt(row['matured_median'], 1)} | {_fmt(row['matured_p75'], 1)} | "
            f"{row['matured_maximum']} |"
        )
    lines += [
        "",
        "## Threshold decision boundary",
        "",
        "This is a pre-OOS diagnostic only. It fits train-only M0/PCA transforms and counts purged training "
        "support; it does not fit quantile target models, inspect OOS prediction quality, calculate the 20 "
        "confirmatory tests, or choose thresholds automatically.",
        "",
        "Owner-frozen M3 settings: eight PCA components, minimum period support 400, and "
        "minimum adjacent-fold principal cosine 0.5. The values are fixed before opening OOS results.",
        "",
        "The period support gate requires at least 400 complete purged training observations in at least "
        "three of four historical periods. The factor stability gate requires every valid adjacent-fold "
        "principal cosine to be at least 0.5; a failure is reported as instability and is not repaired by "
        "threshold relaxation.",
        "",
        "Early folds without enough complete M0 rows are expected to be unavailable for PCA. They are retained "
        "in the fold record rather than causing the preflight to abort. The M3 runner must likewise preserve "
        "their canonical OOS dates with unavailable factor/profile outputs.",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Pre-OOS M3 period-support and train-only PCA factor-stability diagnostic."
    )
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()

    inputs = load_inputs(args.processed_db, args.decision_db)
    _, summary, factor_alignment, counts = build_m3_support_diagnostics(inputs)
    metadata = {
        **counts,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "processed_metadata": inputs.processed_metadata,
        "decision_metadata": inputs.decision_metadata,
    }
    report = build_preflight_report(summary, factor_alignment, metadata)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(report, encoding="utf-8")
    print(f"M3 preflight report written: {args.report}")
    print(
        f"Decision rows: {counts['decision_rows']}; folds: {counts['fold_count']}; "
        f"valid PCA: {counts['pca_valid_folds']}; unavailable PCA: {counts['pca_unavailable_folds']}"
    )
    print(
        "Pre-OOS only: no quantile target models, OOS prediction evaluation, "
        "or confirmatory hypothesis tests were run."
    )


if __name__ == "__main__":
    main()
