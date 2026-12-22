from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from .coordinates import build_raw_coordinate_panel
from .data import DEFAULT_DB, DEFAULT_DECISION_DB, ROOT, TARGET_IDS, load_inputs
from .h6_common import build_future_targets, monthly_expanding_folds, select_profile_training_observations, source_anchor_timestamps\nfrom .hmm_inputs import fit_hmm_a\nfrom .m3_walk_forward import _align_factor_basis

HORIZONS = (5, 20)
PERIODS = ("pre_2020", "2020_2021", "2022_2023", "2024_onward")
DEFAULT_OUTPUT = ROOT / "data" / "gm_dataset" / "h6_shared_state" / "m3_support_diagnostics"


def _period_label(value):
    date = pd.Timestamp(value)
    if date < pd.Timestamp("2020-01-01"):
        return "pre_2020"
    if date < pd.Timestamp("2022-01-01"):
        return "2020_2021"
    if date < pd.Timestamp("2024-01-01"):
        return "2022_2023"
    return "2024_onward"


def build_m3_support_diagnostics(inputs):
    dates = inputs.decision_dates
    targets = build_future_targets(inputs)
    raw = build_raw_coordinate_panel(inputs)
    anchors = source_anchor_timestamps(inputs, dates)
    folds = monthly_expanding_folds(dates)
    fold_complete_inputs = {}
    factor_rows = []
    previous_components = None
    for fold in folds:
        train_raw = raw.iloc[fold.train_indices].reset_index(drop=True)
        transform, train_scores = fit_hmm_a(train_raw)
        _, aligned_components, alignment = _align_factor_basis(
            previous_components, transform.pca.components_
        )
        previous_components = aligned_components.copy()
        fold_complete_inputs[fold.fold_id] = np.isfinite(train_scores).all(axis=1)
        factor_rows.append({
            "fold_id": fold.fold_id,
            "component_count": int(train_scores.shape[1]),
            "mean_loading_cosine": alignment["mean_loading_cosine"],
            "minimum_principal_cosine": alignment["minimum_principal_cosine"],
            "complete_train_factor_rows": int(fold_complete_inputs[fold.fold_id].sum()),
        })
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
    summary = (
        detail.groupby(["instrument_id", "horizon", "period"])["purged_unique_train_targets"]
        .agg(
            minimum="min",
            p25=lambda x: float(x.quantile(0.25)),
            median="median",
            p75=lambda x: float(x.quantile(0.75)),
            maximum="max",
            folds_with_support=lambda x: int((x > 0).sum()),
            fold_count="count",
        )
        .reset_index()
    )
    return detail, summary, pd.DataFrame(factor_rows)


def main():
    parser = argparse.ArgumentParser(
        description="Non-model, pre-OOS support diagnostic for the registered M3 profile periods."
    )
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    inputs = load_inputs(args.processed_db, args.decision_db)
    detail, summary, factor_alignment = build_m3_support_diagnostics(inputs)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    detail.to_csv(args.output_dir / "fold_period_support.csv", index=False)
    summary.to_csv(args.output_dir / "period_support_summary.csv", index=False)
    factor_alignment.to_csv(args.output_dir / "factor_alignment.csv", index=False)
    print(f"M3 support diagnostic rows: {len(detail)}")
    print(f"Summary: {args.output_dir / 'period_support_summary.csv'}")
    print(f"Factor diagnostics: {args.output_dir / 'factor_alignment.csv'}")
    print("This preflight fits only train-fold PCA transforms; it does not fit target quantile models, inspect OOS performance, or emit hypothesis tests.")


if __name__ == "__main__":
    main()
