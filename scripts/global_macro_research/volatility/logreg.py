from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .data import (
    ASSET_IDS, DEFAULT_DB, DEFAULT_DECISION_DB, DEFAULT_OUT,
    EPSILON, HORIZONS, NUMERIC_FEATURES, VENDOR_STATUS,
    build_feature_target_panel, load_decision_dates, load_processed,
)
from .validation import (
    _block_bootstrap_intervals, _holm, _metrics, _permutation_pvalue,
    _purged_training, _sample_weights, _score_probability,
)

C_GRID = (0.01, 0.1, 1.0, 10.0)


def _make_pipeline(c_value: float) -> Pipeline:
    transformer = ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), list(NUMERIC_FEATURES)),
            ("instrument", OneHotEncoder(handle_unknown="ignore", drop="first"), ["instrument_id"]),
        ],
        remainder="drop",
    )
    return Pipeline([
        ("preprocess", transformer),
        ("model", LogisticRegression(
            C=float(c_value), solver="lbfgs",
            fit_intercept=True, class_weight=None, max_iter=2000,
            random_state=17,
        )),
    ])


def _fit(frame: pd.DataFrame, c_value: float, weight_mode: str) -> Pipeline:
    model = _make_pipeline(c_value)
    model.fit(
        frame[[*NUMERIC_FEATURES, "instrument_id"]],
        frame["target"].astype(int),
        model__sample_weight=_sample_weights(frame, weight_mode),
    )
    return model


def _select_c(
    train: pd.DataFrame, weight_mode: str, rolling_years: int | None, min_train_rows: int
) -> tuple[float, str]:
    """Select C on one contiguous, three-month chronological validation block."""
    months = sorted(train["decision_date"].dt.to_period("M").unique())
    if len(months) < 4:
        return 1.0, "C_SELECTION_FALLBACK_TOO_FEW_MONTHS"
    validation_months = months[-3:]
    validation_start = validation_months[0].start_time
    validation = train.loc[
        train["decision_date"].dt.to_period("M").isin(validation_months)
    ].copy()
    subtrain = _purged_training(train, validation_start, rolling_years)
    if len(subtrain) < min_train_rows or subtrain["target"].nunique() < 2:
        return 1.0, "C_SELECTION_FALLBACK_INSUFFICIENT_INNER_TRAIN"
    if len(validation) == 0 or validation["target"].nunique() < 2:
        return 1.0, "C_SELECTION_FALLBACK_INSUFFICIENT_INNER_VALIDATION"
    scores: dict[float, float] = {}
    for c_value in C_GRID:
        try:
            model = _fit(subtrain, c_value, weight_mode)
            p = model.predict_proba(validation[[*NUMERIC_FEATURES, "instrument_id"]])[:, 1]
            scores[c_value] = _score_probability(
                validation["target"].to_numpy(int), p,
                _sample_weights(validation, weight_mode),
            )
        except (ValueError, FloatingPointError):
            continue
    if not scores:
        return 1.0, "C_SELECTION_FALLBACK_NO_VALID_INNER_FIT"
    selected = min(scores, key=lambda c: (scores[c], c))
    return float(selected), "THREE_MONTH_CHRONOLOGICAL_VALIDATION_BRIER"


def run_experiment(
    input_db: Path = DEFAULT_DB, output_dir: Path = DEFAULT_OUT,
    min_train_years: int = 3, rolling_years: int = 5,
    min_train_rows: int = 500, bootstrap_repetitions: int = 300,
    decision_panel_db: Path = DEFAULT_DECISION_DB,
    permutation_repetitions: int = 9999,
) -> dict:
    metadata, series, _ = load_processed(input_db)
    decision_dates = load_decision_dates(decision_panel_db, metadata)
    panel = build_feature_target_panel(series, decision_dates)
    output_dir.mkdir(parents=True, exist_ok=True)
    panel_path = output_dir / "feature_target_panel.csv"
    panel.to_csv(panel_path, index=False)

    all_predictions = []
    fold_rows = []
    coverage_rows = []
    for horizon in HORIZONS:
        status_col = f"target_status_h{horizon}"
        end_col = f"target_end_close_date_h{horizon}"
        start_col = f"target_start_close_date_h{horizon}"
        frame = panel.loc[
            (panel["feature_status"] == "OK")
            & panel[status_col].isin(["OK", "VENDOR_CONTINUOUS_ASSUMPTION"])
            & panel[f"target_{horizon}"].notna()
        ].copy()
        frame = frame.rename(columns={
            f"target_{horizon}": "target",
            end_col: "target_end_close_date",
            start_col: "target_start_close_date",
        })
        frame["target"] = frame["target"].astype(int)
        for iid in ASSET_IDS:
            sub = frame[frame["instrument_id"] == iid]
            raw_sub = panel[panel["instrument_id"] == iid]
            feature_counts = raw_sub["feature_status"].value_counts().to_dict()
            target_counts = raw_sub[status_col].value_counts().to_dict()
            coverage_rows.append({
                "horizon": horizon, "instrument_id": iid,
                "decision_rows": int(len(raw_sub)),
                "feature_valid_rows": int((raw_sub["feature_status"] == "OK").sum()),
                "target_valid_rows": int(raw_sub[status_col].isin(["OK", "VENDOR_CONTINUOUS_ASSUMPTION"]).sum()),
                "model_eligible_rows": int(len(sub)),
                "feature_status_counts": json.dumps(feature_counts, ensure_ascii=False, sort_keys=True),
                "target_status_counts": json.dumps(target_counts, ensure_ascii=False, sort_keys=True),
                "first_valid_date": sub["decision_date"].min().date().isoformat() if len(sub) else None,
                "last_valid_date": sub["decision_date"].max().date().isoformat() if len(sub) else None,
                "positive_rate": float(sub["target"].mean()) if len(sub) else np.nan,
            })
        first_dates = frame.groupby("instrument_id")["decision_date"].min()
        if len(first_dates) < len(ASSET_IDS):
            raise RuntimeError(f"H{horizon}: at least one instrument has no valid examples")
        first_oos = max(first_dates) + pd.DateOffset(years=min_train_years)
        first_month = first_oos.to_period("M").start_time
        last_month = frame["decision_date"].max().to_period("M")
        months = pd.period_range(first_month.to_period("M"), last_month, freq="M")
        initial_train = _purged_training(frame, months[0].start_time, None)
        if len(initial_train) < min_train_rows or initial_train["target"].nunique() < 2:
            selected_c, c_status = 1.0, "C_SELECTION_FALLBACK_INSUFFICIENT_INITIAL_TRAIN"
        else:
            selected_c, c_status = _select_c(initial_train, "equal_asset", None, min_train_rows)

        for month in months:
            test_start = month.start_time
            test_end = (month + 1).start_time
            test = frame.loc[
                (frame["decision_date"] >= test_start)
                & (frame["decision_date"] < test_end)
            ].copy()
            for wf_scheme, rolling in (("expanding", None), ("rolling_5y", rolling_years)):
                for weight_mode in ("equal_asset", "natural_rows"):
                    train = _purged_training(frame, test_start, rolling)
                    if len(train) < min_train_rows or train["target"].nunique() < 2 or test.empty:
                        fold_rows.append({
                            "horizon": horizon, "wf_scheme": wf_scheme,
                            "weight_scheme": weight_mode, "fold_month": str(month),
                            "train_rows": len(train), "test_rows": len(test),
                            "fold_status": "SKIPPED_INSUFFICIENT_TRAIN_OR_TEST",
                        })
                        continue
                    try:
                        model = _fit(train, selected_c, weight_mode)
                        probabilities = model.predict_proba(
                            test[[*NUMERIC_FEATURES, "instrument_id"]]
                        )[:, 1]
                    except (ValueError, FloatingPointError) as exc:
                        fold_rows.append({
                            "horizon": horizon, "wf_scheme": wf_scheme,
                            "weight_scheme": weight_mode, "fold_month": str(month),
                            "train_rows": len(train), "test_rows": len(test),
                            "fold_status": f"MODEL_FIT_FAILED:{type(exc).__name__}",
                        })
                        continue
                    prediction = test[[
                        "decision_date", "instrument_id", "target", f"rv_past_{horizon}",
                        f"rv_future_{horizon}", "target_start_close_date", "target_end_close_date",
                        "feature_status", status_col,
                    ]].copy()
                    prediction = prediction.rename(columns={
                        "target": "actual_class",
                        f"rv_past_{horizon}": "rv_past",
                        f"rv_future_{horizon}": "rv_future",
                        status_col: "target_status",
                    })
                    prediction["horizon"] = horizon
                    prediction["wf_scheme"] = wf_scheme
                    prediction["weight_scheme"] = weight_mode
                    prediction["prob_increase"] = probabilities
                    prediction["predicted_class"] = (probabilities >= 0.5).astype(int)
                    prediction["selected_C"] = selected_c
                    prediction["C_selection_status"] = c_status
                    prediction["fold_month"] = str(month)
                    prediction["vendor_assumption"] = prediction["target_status"].eq("VENDOR_CONTINUOUS_ASSUMPTION")
                    all_predictions.append(prediction)
                    fold_rows.append({
                        "horizon": horizon, "wf_scheme": wf_scheme,
                        "weight_scheme": weight_mode, "fold_month": str(month),
                        "train_rows": len(train), "test_rows": len(test),
                        "train_start": train["decision_date"].min().date().isoformat(),
                        "train_end_decision_date": train["decision_date"].max().date().isoformat(),
                        "test_start": test_start.date().isoformat(),
                        "test_end_exclusive": test_end.date().isoformat(),
                        "selected_C": selected_c, "C_selection_status": c_status,
                        "fold_status": "OK",
                    })

    predictions = pd.concat(all_predictions, ignore_index=True) if all_predictions else pd.DataFrame()
    folds = pd.DataFrame(fold_rows)
    coverage = pd.DataFrame(coverage_rows)
    predictions_path = output_dir / "oos_predictions.csv"
    folds_path = output_dir / "folds.csv"
    coverage_path = output_dir / "coverage.csv"
    predictions.to_csv(predictions_path, index=False)
    folds.to_csv(folds_path, index=False)
    coverage.to_csv(coverage_path, index=False)

    metric_rows = []
    if not predictions.empty:
        group_cols = ["horizon", "wf_scheme", "weight_scheme"]
        for keys, group in predictions.groupby(group_cols):
            horizon, wf_scheme, weight_mode = keys
            for iid in [*ASSET_IDS, "ALL"]:
                subset = group if iid == "ALL" else group[group["instrument_id"] == iid]
                if subset.empty:
                    continue
                values = _metrics(subset)
                intervals = _block_bootstrap_intervals(
                    subset, repetitions=bootstrap_repetitions,
                    seed=17 + int(horizon) + len(str(iid)),
                )
                for metric, (lo, hi) in intervals.items():
                    values[f"{metric}_ci95_low"] = lo
                    values[f"{metric}_ci95_high"] = hi
                values.update({
                    "horizon": int(horizon), "wf_scheme": wf_scheme,
                    "weight_scheme": weight_mode, "instrument_id": iid,
                })
                if wf_scheme == "expanding" and weight_mode == "equal_asset" and iid not in ("ALL", "MACRO_AVERAGE"):
                    values["association_permutation_p"] = _permutation_pvalue(
                        subset, permutations=permutation_repetitions
                    )
                else:
                    values["association_permutation_p"] = np.nan
                metric_rows.append(values)

    metrics = pd.DataFrame(metric_rows)
    if not metrics.empty:
        macro_rows = []
        metric_columns = [
            "positive_rate", "mean_probability", "calibration_error_10bin",
            "association_spearman_rho", "brier", "log_loss", "accuracy",
            "balanced_accuracy", "mcc", "precision", "recall",
        ]
        for (horizon, wf_scheme, weight_mode), group in metrics[metrics["instrument_id"] != "ALL"].groupby(
            ["horizon", "wf_scheme", "weight_scheme"]
        ):
            row = {
                "horizon": horizon, "wf_scheme": wf_scheme,
                "weight_scheme": weight_mode, "instrument_id": "MACRO_AVERAGE",
                "n": int(group["n"].sum()),
            }
            for col in metric_columns:
                row[col] = float(group[col].mean())
            for col in ("tn", "fp", "fn", "tp"):
                row[col] = int(group[col].sum())
            for col in [c for c in group.columns if c.endswith("_ci95_low") or c.endswith("_ci95_high")]:
                row[col] = np.nan
            row["association_permutation_p"] = np.nan
            row["association_p_holm_20"] = np.nan
            macro_rows.append(row)
        metrics = pd.concat([metrics, pd.DataFrame(macro_rows)], ignore_index=True)
    primary_mask = (
        (metrics["wf_scheme"] == "expanding")
        & (metrics["weight_scheme"] == "equal_asset")
        & (~metrics["instrument_id"].isin(["ALL", "MACRO_AVERAGE"]))
    ) if not metrics.empty else []
    if not metrics.empty:
        primary = metrics.loc[primary_mask].copy()
        primary = primary.sort_values(["horizon", "instrument_id"]).reset_index()
        primary["association_p_holm_20"] = _holm(primary["association_permutation_p"].tolist())
        metrics["association_p_holm_20"] = np.nan
        for _, row in primary.iterrows():
            mask = (
                (metrics["horizon"] == row["horizon"])
                & (metrics["instrument_id"] == row["instrument_id"])
                & (metrics["wf_scheme"] == "expanding")
                & (metrics["weight_scheme"] == "equal_asset")
            )
            metrics.loc[mask, "association_p_holm_20"] = row["association_p_holm_20"]
    metrics_path = output_dir / "metrics.csv"
    metrics.to_csv(metrics_path, index=False)

    run_metadata = {
        "experiment": "H3-A pooled Logistic Regression",
        "processing_version": metadata.get("processing_version"),
        "source_inventory_fingerprint": metadata.get("source_inventory_fingerprint"),
        "assets": list(ASSET_IDS), "horizons": list(HORIZONS),
        "features": list(NUMERIC_FEATURES), "epsilon_for_log_rv": EPSILON,
        "model": "L2 LogisticRegression, lbfgs, instrument one-hot, train-only StandardScaler",
        "C_grid": list(C_GRID), "class_weight": None,
        "target": "1 iff future sum of H squared daily log returns > trailing H sum; equality=0",
        "decision_calendar": "canonical decision_points from global_macro_decision_panel.sqlite, validated against processed database fingerprint/version; repeated stale rows deduplicated by instrument and last-known close date, keeping the first decision state",
        "decision_panel_db": str(decision_panel_db),
        "min_train_years": min_train_years, "rolling_years": rolling_years,
        "oos_fold": "monthly; refit monthly; expanding primary; rolling_5y robustness",
        "purge": "training target_end_close_date must be strictly before validation/test start date",
        "inner_validation": "one contiguous last-three-month validation block inside the initial pre-OOS expanding/equal-weight train; chronological; purged; selected C frozen for the full OOS experiment and reused across WF/weight robustness variants",
        "weight_schemes": ["equal_asset", "natural_rows"],
        "missing_features": "no imputation; rows lacking complete 63-return history are excluded and counted in panel",
        "baseline": "none, per explicit experiment design decision",
        "state_diagnostics": "PIT LOW/MID/HIGH states from per-instrument rolling 756-observation RV_past distribution; prior-only 1/3 and 2/3 quantiles, minimum 252 prior observations; thresholds shifted one row",
        "neutral_zone": "not included; no neutral-zone threshold was approved",
        "primary_metrics": ["Brier Score", "Log Loss"],
        "diagnostics": [
            "Balanced Accuracy", "MCC", "Accuracy", "Precision", "Recall",
            "confusion counts", "positive rate", "10-bin calibration error",
            "mean forecast probability",
        ],
        "uncertainty": f"{bootstrap_repetitions}-rep moving circular block bootstrap, 40 decision-state dates per block",
        "multiple_testing": f"circular-shift Spearman association permutation test on primary expanding/equal-weight forecasts; {permutation_repetitions} Monte Carlo draws; FFT all-shift correlation; Holm correction across the full 20 instrument-horizon family",
        "random_seed": 17,
        "sample_upper_bound_inclusive": metadata.get("sample_upper_bound_inclusive"),
    }
    metadata_path = output_dir / "run_metadata.json"
    metadata_path.write_text(json.dumps(run_metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    # Run the complete H3-A robustness pack from this same experiment invocation.
    from .diagnostics import run_diagnostics
    diagnostic_summary = run_diagnostics(output_dir)
    run_metadata["robustness_diagnostics"] = diagnostic_summary
    metadata_path.write_text(json.dumps(run_metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    from .summarize_logreg import build_report
    report_path = Path(__file__).resolve().parents[3] / "docs/research/global_macro_trading/reports/stage1_h3_a_logreg_report.md"
    build_report(output_dir, report_path)

    return {
        "panel_rows": int(len(panel)), "oos_prediction_rows": int(len(predictions)),
        "fold_rows": int(len(folds)), "metric_rows": int(len(metrics)),
        "diagnostics": diagnostic_summary, "human_report": str(report_path),
        "outputs": [str(p) for p in (
            panel_path, predictions_path, folds_path, coverage_path, metrics_path,
            output_dir / "temporal_stability.csv", output_dir / "pit_state_metrics.csv",
            output_dir / "feature_ablation.csv", output_dir / "feature_coefficients.csv",
            metadata_path,
        )],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run pooled H3-A Logistic Regression walk-forward experiment.")
    parser.add_argument("--input-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--min-train-years", type=int, default=3)
    parser.add_argument("--rolling-years", type=int, default=5)
    parser.add_argument("--min-train-rows", type=int, default=500)
    parser.add_argument("--bootstrap-repetitions", type=int, default=300)
    parser.add_argument("--permutation-repetitions", type=int, default=9999)
    args = parser.parse_args()
    result = run_experiment(
        args.input_db, args.output_dir, args.min_train_years,
        args.rolling_years, args.min_train_rows, args.bootstrap_repetitions,
        args.decision_panel_db, args.permutation_repetitions,
    )
    print("H3-A LOGISTIC REGRESSION COMPLETE")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
