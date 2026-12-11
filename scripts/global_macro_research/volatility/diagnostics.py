from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .data import ASSET_IDS, HORIZONS, NUMERIC_FEATURES
from .validation import _metrics, _purged_training, _sample_weights

FEATURES = tuple(NUMERIC_FEATURES)
MIN_STATE_HISTORY = 252
STATE_LOOKBACK = 756


def _model(features: tuple[str, ...], c_value: float) -> Pipeline:
    prep = ColumnTransformer([
        ("numeric", StandardScaler(), list(features)),
        ("instrument", OneHotEncoder(handle_unknown="ignore", drop="first"), ["instrument_id"]),
    ])
    return Pipeline([
        ("preprocess", prep),
        ("model", LogisticRegression(
            C=float(c_value), solver="lbfgs", fit_intercept=True,
            class_weight=None, max_iter=2000, random_state=17,
        )),
    ])


def _fit_predict(train: pd.DataFrame, test: pd.DataFrame, features: tuple[str, ...], c_value: float):
    model = _model(features, c_value)
    model.fit(
        train[[*features, "instrument_id"]],
        train["target"].astype(int),
        model__sample_weight=_sample_weights(train, "equal_asset"),
    )
    return model, model.predict_proba(test[[*features, "instrument_id"]])[:, 1]


def _temporal_diagnostics(predictions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    p = predictions.loc[
        predictions["wf_scheme"].eq("expanding") & predictions["weight_scheme"].eq("equal_asset")
    ].copy()
    p["decision_date"] = pd.to_datetime(p["decision_date"])
    p["period_year"] = p["decision_date"].dt.year.astype(str)
    p["period_halfyear"] = (
        p["decision_date"].dt.year.astype(str) + "-H"
        + np.where(p["decision_date"].dt.month <= 6, "1", "2")
    )
    for period_col, period_type in (("period_year", "calendar_year"), ("period_halfyear", "calendar_halfyear")):
        for (h, iid, period), group in p.groupby(["horizon", "instrument_id", period_col]):
            if len(group) < 30:
                continue
            metrics = _metrics(group)
            rows.append({"horizon": int(h), "instrument_id": iid, "period_type": period_type,
                         "period": period, **metrics})
        for (h, period), group in p.groupby(["horizon", period_col]):
            metrics = _metrics(group)
            rows.append({"horizon": int(h), "instrument_id": "ALL_ASSETS",
                         "period_type": period_type, "period": period, **metrics})
    return pd.DataFrame(rows)


def _pit_states(panel: pd.DataFrame, predictions: pd.DataFrame) -> pd.DataFrame:
    p = predictions.loc[
        predictions["wf_scheme"].eq("expanding") & predictions["weight_scheme"].eq("equal_asset")
    ].copy()
    p["decision_date"] = pd.to_datetime(p["decision_date"])
    rows = []
    for h in HORIZONS:
        rv_col = f"rv_past_{h}"
        eligible = panel.loc[panel["feature_status"].eq("OK"), [
            "decision_date", "instrument_id", rv_col
        ]].copy()
        eligible["decision_date"] = pd.to_datetime(eligible["decision_date"])
        eligible = eligible.sort_values(["instrument_id", "decision_date"])
        states = []
        for iid, group in eligible.groupby("instrument_id", sort=False):
            values = group[rv_col].astype(float)
            # Rolling thresholds are shifted: the current observation never helps define its own state.
            q_low = values.rolling(STATE_LOOKBACK, min_periods=MIN_STATE_HISTORY).quantile(1 / 3).shift(1)
            q_high = values.rolling(STATE_LOOKBACK, min_periods=MIN_STATE_HISTORY).quantile(2 / 3).shift(1)
            label = np.where(values < q_low, "LOW",
                    np.where(values > q_high, "HIGH", "MID"))
            state_frame = group[["decision_date", "instrument_id"]].copy()
            state_frame["state"] = label
            state_frame.loc[q_low.isna() | q_high.isna(), "state"] = "INSUFFICIENT_PIT_HISTORY"
            states.append(state_frame)
        state_frame = pd.concat(states, ignore_index=True)
        merged = p.loc[p["horizon"].eq(h)].merge(
            state_frame, on=["decision_date", "instrument_id"], how="left", validate="many_to_one"
        )
        for (iid, state), group in merged.groupby(["instrument_id", "state"], dropna=False):
            if state == "INSUFFICIENT_PIT_HISTORY" or pd.isna(state) or len(group) < 30:
                continue
            rows.append({"horizon": h, "instrument_id": iid, "pit_vol_state": state, **_metrics(group)})
        for state, group in merged.groupby("state", dropna=False):
            if state == "INSUFFICIENT_PIT_HISTORY" or pd.isna(state) or len(group) < 30:
                continue
            rows.append({"horizon": h, "instrument_id": "ALL_ASSETS",
                         "pit_vol_state": state, **_metrics(group)})
    return pd.DataFrame(rows)


def _ablation_diagnostics(panel: pd.DataFrame, predictions: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, coefficient_rows = [], []
    primary = predictions.loc[
        predictions["wf_scheme"].eq("expanding") & predictions["weight_scheme"].eq("equal_asset")
    ].copy()
    primary["decision_date"] = pd.to_datetime(primary["decision_date"])
    for h in HORIZONS:
        status_col = f"target_status_h{h}"
        frame = panel.loc[
            panel["feature_status"].eq("OK")
            & panel[status_col].isin(["OK", "VENDOR_CONTINUOUS_ASSUMPTION"])
            & panel[f"target_{h}"].notna()
        ].copy()
        frame = frame.rename(columns={
            f"target_{h}": "target",
            f"target_end_close_date_h{h}": "target_end_close_date",
        })
        frame["decision_date"] = pd.to_datetime(frame["decision_date"])
        frame["target_end_close_date"] = pd.to_datetime(frame["target_end_close_date"])
        oos = primary.loc[primary["horizon"].eq(h)]
        if oos.empty:
            continue
        months = sorted(oos["fold_month"].unique())
        for month in months:
            test_start = pd.Period(month, freq="M").start_time
            test_end = test_start + pd.DateOffset(months=1)
            test = frame.loc[
                frame["decision_date"].ge(test_start) & frame["decision_date"].lt(test_end)
            ].copy()
            train = _purged_training(frame, test_start, None)
            if len(train) < 500 or train["target"].nunique() < 2 or test.empty:
                continue
            month_oos = oos.loc[oos["fold_month"].eq(month)]
            c_values = month_oos["selected_C"].dropna().unique()
            c_value = float(c_values[0]) if len(c_values) else 1.0
            try:
                base_model, base_p = _fit_predict(train, test, FEATURES, c_value)
            except (ValueError, FloatingPointError):
                continue
            base = test[["decision_date", "instrument_id", "target"]].copy()
            base["prob_increase"] = base_p
            base["ablation"] = "FULL_MODEL"
            base["horizon"] = h
            base["fold_month"] = month
            rows.append(base)
            try:
                names = base_model.named_steps["preprocess"].get_feature_names_out()
                coefs = base_model.named_steps["model"].coef_[0]
                for name, coef in zip(names, coefs):
                    coefficient_rows.append({
                        "horizon": h, "fold_month": month, "model_feature": name,
                        "coefficient_standardized": float(coef),
                        "abs_coefficient": abs(float(coef)),
                    })
            except (AttributeError, ValueError):
                pass
            for dropped in FEATURES:
                reduced = tuple(f for f in FEATURES if f != dropped)
                try:
                    _, p_drop = _fit_predict(train, test, reduced, c_value)
                except (ValueError, FloatingPointError):
                    continue
                ablated = test[["decision_date", "instrument_id", "target"]].copy()
                ablated["prob_increase"] = p_drop
                ablated["ablation"] = f"DROP:{dropped}"
                ablated["horizon"] = h
                ablated["fold_month"] = month
                rows.append(ablated)

    raw = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
    metrics_rows = []
    if not raw.empty:
        for (h, iid, ablation), group in raw.groupby(["horizon", "instrument_id", "ablation"]):
            shaped = group.rename(columns={"target": "actual_class"})
            metrics_rows.append({"horizon": h, "instrument_id": iid, "ablation": ablation, **_metrics(shaped)})
        for (h, ablation), group in raw.groupby(["horizon", "ablation"]):
            shaped = group.rename(columns={"target": "actual_class"})
            metrics_rows.append({"horizon": h, "instrument_id": "ALL_ASSETS", "ablation": ablation, **_metrics(shaped)})
    metric_frame = pd.DataFrame(metrics_rows)
    if not metric_frame.empty:
        baseline = metric_frame.loc[metric_frame["ablation"].eq("FULL_MODEL"),
                                    ["horizon", "instrument_id", "brier", "log_loss"]].rename(
            columns={"brier": "full_brier", "log_loss": "full_log_loss"}
        )
        metric_frame = metric_frame.merge(baseline, on=["horizon", "instrument_id"], how="left", validate="many_to_one")
        metric_frame["delta_brier_vs_full"] = metric_frame["brier"] - metric_frame["full_brier"]
        metric_frame["delta_log_loss_vs_full"] = metric_frame["log_loss"] - metric_frame["full_log_loss"]
    return metric_frame, pd.DataFrame(coefficient_rows)


def run_diagnostics(output_dir: Path) -> dict:
    panel = pd.read_csv(output_dir / "feature_target_panel.csv", parse_dates=["decision_date"])
    predictions = pd.read_csv(output_dir / "oos_predictions.csv", parse_dates=["decision_date"])
    temporal = _temporal_diagnostics(predictions)
    states = _pit_states(panel, predictions)
    ablation, coefficients = _ablation_diagnostics(panel, predictions)
    outputs = {
        "temporal_stability.csv": temporal,
        "pit_state_metrics.csv": states,
        "feature_ablation.csv": ablation,
        "feature_coefficients.csv": coefficients,
    }
    for name, frame in outputs.items():
        frame.to_csv(output_dir / name, index=False)
    return {
        "temporal_rows": len(temporal), "pit_state_rows": len(states),
        "ablation_rows": len(ablation), "coefficient_rows": len(coefficients),
        "diagnostics": list(outputs),
        "pit_state_definition": (
            "Per-instrument rolling 756-observation RV_past distribution; "
            "LOW below prior-only 1/3 quantile, HIGH above prior-only 2/3 quantile, MID otherwise; "
            "minimum 252 prior observations; thresholds shifted by one row."
        ),
        "ablation": "Monthly expanding walk-forward refits on the same primary OOS months; same frozen C; equal-asset weights; one feature removed at a time.",
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run H3-A robustness diagnostics from saved OOS artifacts.")
    parser.add_argument("--input-dir", type=Path, default=Path(__file__).resolve().parents[3] / "data/gm_dataset/h3_a_logreg")
    args = parser.parse_args()
    print(json.dumps(run_diagnostics(args.input_dir), ensure_ascii=False, indent=2))
