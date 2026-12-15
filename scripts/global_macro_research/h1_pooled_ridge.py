from __future__ import annotations

import argparse
import json
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from .h1_pooled_logreg import (
    FEATURES, HORIZON, MIN_TRAIN_DATES, MIN_TRAIN_YEARS,
    build_model_panel, md_table,
)
from .h1_pooled_rs import BOOTSTRAP_BLOCK, BOOTSTRAP_REPETITIONS, _feature_and_target, block_bootstrap_mean
from .volatility.data import DEFAULT_DB, DEFAULT_DECISION_DB, load_processed, load_decision_dates

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "h1_pooled_ridge"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h1_pooled_ridge_report.md"
ALPHA = 1.0
SEED = 20261225


def training_dates_for_month(panel: pd.DataFrame, month_start: pd.Timestamp) -> pd.DataFrame:
    """Ridge retains tied realized-return dates; target ranks use average ties."""
    date_level = panel.groupby("decision_date").agg(
        max_end=("max_target_end_close_date_h20", "max")
    )
    eligible = date_level.index[
        (date_level.index < month_start) & (date_level["max_end"] < month_start)
    ]
    return panel.loc[panel["decision_date"].isin(eligible)].copy()


def run_walk_forward(panel: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    predictions, folds = [], []
    dates = pd.DatetimeIndex(panel["decision_date"].drop_duplicates().sort_values())
    periods = sorted({d.to_period("M") for d in dates})
    for period in periods:
        month_start = pd.Timestamp(period.start_time).normalize()
        oos_dates = dates[dates.to_period("M") == period]
        train = training_dates_for_month(panel, month_start)
        train_dates = pd.DatetimeIndex(train["decision_date"].drop_duplicates().sort_values())
        status, reason = "OK", ""
        if len(train_dates) < MIN_TRAIN_DATES:
            status, reason = "INSUFFICIENT_TRAIN_DATES", f"{len(train_dates)} < {MIN_TRAIN_DATES}"
        elif train_dates.min() > month_start - pd.DateOffset(years=MIN_TRAIN_YEARS):
            status, reason = "INSUFFICIENT_TRAIN_HISTORY", "Less than five calendar years"

        scaler_x = scaler_y = model = None
        if status == "OK":
            scaler_x = StandardScaler()
            scaler_y = StandardScaler()
            x_train = scaler_x.fit_transform(train.loc[:, FEATURES].to_numpy(float))
            y_train = scaler_y.fit_transform(train[["future_h20_rank"]].to_numpy(float)).ravel()
            model = Ridge(alpha=ALPHA, fit_intercept=True)
            model.fit(x_train, y_train)

        folds.append({
            "fold_month": str(period), "oos_dates": len(oos_dates),
            "train_dates": len(train_dates), "train_rows": len(train),
            "train_start": train_dates.min().date().isoformat() if len(train_dates) else None,
            "train_end": train_dates.max().date().isoformat() if len(train_dates) else None,
            "status": status, "reason": reason,
            "coef_rs20_rank": float(model.coef_[0]) if status == "OK" else np.nan,
            "coef_rs60_rank": float(model.coef_[1]) if status == "OK" else np.nan,
            "intercept": float(model.intercept_) if status == "OK" else np.nan,
        })
        for date in oos_dates:
            cross = panel.loc[panel["decision_date"].eq(date)].copy()
            x_oos = scaler_x.transform(cross.loc[:, FEATURES].to_numpy(float)) if model is not None else None
            score = scaler_y.inverse_transform(model.predict(x_oos).reshape(-1, 1)).ravel() if model is not None else np.full(len(cross), np.nan)
            cross["fold_month"] = str(period)
            cross["fold_status"] = status
            cross["train_dates"] = len(train_dates)
            cross["score_ridge"] = score
            predictions.append(cross)
    if not predictions:
        raise RuntimeError("Walk-forward produced no OOS rows")
    return pd.concat(predictions, ignore_index=True), pd.DataFrame(folds)


def cutoff_tie(values: np.ndarray) -> bool:
    values = np.asarray(values, dtype=float)
    order = np.argsort(-values, kind="mergesort")
    return bool(np.isclose(values[order[4]], values[order[5]], rtol=1e-12, atol=1e-14))


def top5_metrics(scores: np.ndarray, actual: np.ndarray) -> tuple[bool, float, float]:
    if cutoff_tie(scores):
        return True, np.nan, np.nan
    order = np.argsort(-scores, kind="mergesort")
    top = float(np.mean(actual[order[:5]]))
    bottom = float(np.mean(actual[order[5:]]))
    return False, top - float(np.mean(actual)), top - bottom


def evaluate(pred: pd.DataFrame) -> pd.DataFrame:
    valid = pred.loc[pred["score_ridge"].notna()].copy()
    rows = []
    for date, raw in valid.groupby("decision_date", sort=True):
        g = raw.set_index("instrument_id").reindex(sorted(pred["instrument_id"].unique()))
        scores = g["score_ridge"].to_numpy(float)
        rs = g["rs20"].to_numpy(float)
        actual = g["future_return_h20"].to_numpy(float)
        if len(g) != 10 or not (np.isfinite(scores).all() and np.isfinite(rs).all() and np.isfinite(actual).all()):
            continue
        tie_model, model_all, model_bottom = top5_metrics(scores, actual)
        tie_rs, rs_all, rs_bottom = top5_metrics(rs, actual)
        common = not tie_model and not tie_rs
        rho_model = float(spearmanr(scores, actual).statistic)
        rho_rs = float(spearmanr(rs, actual).statistic)
        rows.append({
            "decision_date": pd.Timestamp(date),
            "rank_ic_ridge": rho_model, "rank_ic_rs20": rho_rs,
            "rank_ic_delta": rho_model-rho_rs,
            "ridge_cutoff_tie": tie_model, "rs20_cutoff_tie": tie_rs,
            "top5_common_eligible": common,
            "top5_all_ridge": model_all if common else np.nan,
            "top5_all_rs20": rs_all if common else np.nan,
            "top5_all_delta": model_all-rs_all if common else np.nan,
            "top5_bottom_ridge": model_bottom if common else np.nan,
            "top5_bottom_rs20": rs_bottom if common else np.nan,
            "top5_bottom_delta": model_bottom-rs_bottom if common else np.nan,
        })
    daily = pd.DataFrame(rows)
    if daily.empty:
        raise RuntimeError("No valid OOS Ridge predictions available")
    return daily


def paired_inference(daily: pd.DataFrame, timeline: pd.DatetimeIndex, repetitions: int) -> pd.DataFrame:
    rows = []
    for metric, label, seed in (
        ("rank_ic_delta", "Rank IC improvement vs simple RS20", SEED+1),
        ("top5_all_delta", "Top5-All improvement vs simple RS20", SEED+2),
    ):
        values = np.full(len(timeline), np.nan)
        indexed = daily.set_index("decision_date")[metric]
        positions = timeline.get_indexer(indexed.index)
        ok = positions >= 0
        values[positions[ok]] = indexed.to_numpy(float)[ok]
        result = block_bootstrap_mean(values, repetitions=repetitions, block=BOOTSTRAP_BLOCK, seed=seed)
        rows.append({
            "metric": metric, "metric_label": label, **result,
            "minimum_coverage_pass": bool(result["n"] >= 800),
            "bootstrap_seed": seed, "holm_family_size": 4,
            "holm_status": "PENDING_LOGREG_RIDGE_COMBINED",
        })
    return pd.DataFrame(rows)


def annual_summary(daily: pd.DataFrame) -> pd.DataFrame:
    rows=[]
    for year,g in daily.assign(year=daily["decision_date"].dt.year).groupby("year",sort=True):
        rows.append({
            "year":int(year), "rank_ic_dates":int(g["rank_ic_delta"].count()),
            "top5_common_dates":int(g["top5_all_delta"].count()),
            "mean_rank_ic_ridge":float(g["rank_ic_ridge"].mean()),
            "mean_rank_ic_rs20":float(g["rank_ic_rs20"].mean()),
            "mean_rank_ic_delta":float(g["rank_ic_delta"].mean()),
            "mean_top5_all_ridge":float(g["top5_all_ridge"].mean()),
            "mean_top5_all_rs20":float(g["top5_all_rs20"].mean()),
            "mean_top5_all_delta":float(g["top5_all_delta"].mean()),
        })
    return pd.DataFrame(rows)


def render_report(pred, folds, daily, annual, inference, meta) -> str:
    return "\n".join([
        "# H1 pooled Ridge — H20 OOS challenger", "",
        f"**Run timestamp UTC:** {meta['run_timestamp_utc']}",
        f"**Inference status:** {meta['inference_status']}", "",
        "## Frozen specification", "",
        "- Fixed ten-instrument pooled inter-class universe; H20 only.",
        "- Features: RS20_rank and RS60_rank; within-date ascending average percentile rank (average_rank - 1) / 9.",
        "- Continuous target: realized H20 cumulative-return percentile rank, average ties, same [0,1] formula.",
        "- Pooled Ridge regression, alpha=1, common coefficients; no tuning.",
        "- StandardScaler fitted to predictors and target on training rows only; OOS predictions inverse-transformed to target rank scale.",
        "- Monthly expanding WF; at least five calendar years and 800 eligible training dates.",
        "- All H20 target intervals must mature strictly before the first calendar day of OOS month. Tied realized returns are retained using average target ranks.",
        "- Paired comparison to frozen simple RS20; same common OOS dates and ranking metrics.", "",
        "## Coverage", "",
        f"- Complete feature/target dates: {meta['eligible_dates']:,}",
        f"- Monthly folds: {meta['fold_count']:,}; successful: {meta['successful_folds']:,}",
        f"- OOS prediction dates: {meta['prediction_dates']:,}; instrument rows: {meta['prediction_rows']:,}", "",
        "### Fold diagnostics", "", md_table(folds), "",
        "## Paired ranking comparison vs frozen simple RS20", "",
        f"- Rank IC dates: {meta['rank_ic_dates']:,}; Top5 common dates: {meta['top5_common_dates']:,}.", "",
        md_table(inference[["metric_label","n","mean","ci95_low","ci95_high","p_one_sided","minimum_coverage_pass","holm_status"]]), "",
        "Inference: circular moving-block bootstrap over the complete canonical decision calendar; block=40 calendar days; 9,999 repetitions; seed base=20261225. Holm family size four covers LogReg/Ridge × Rank IC/Top5-All; adjustment is pending the combined final comparison. p-values shown here are interim, unadjusted.", "",
        "### Annual diagnostics", "", md_table(annual), "",
        "## Interpretation boundary", "",
        "This is an OOS model-component comparison, not an untouched holdout, portfolio backtest or executable P&L. Ridge advances only if paired improvement over simple RS20 is positive for both Rank IC and Top5-All, both two-sided 95% CI lower bounds exceed zero, both one-sided p-values survive Holm correction across the four registered ML tests, and temporal/class/instrument diagnostics do not reveal material instability. The final Holm correction and three-way matched-date comparison are performed after LogReg and Ridge results are available.", "",
        "No Sharpe, Sortino, CAGR, MDD, equity curve, turnover, sizing, execution costs or portfolio weights are calculated.", "",
        "Files: feature_target_panel.csv, oos_predictions.csv, daily_metrics.csv, fold_diagnostics.csv, annual_metrics.csv, inference.csv, run_metadata.json.", "",
        "Commit presence does not imply local tests or SQLite execution have run.", ""
    ])


def run(input_db=DEFAULT_DB, decision_panel_db=DEFAULT_DECISION_DB, output_dir=DEFAULT_OUT,
        report_path=DEFAULT_REPORT, repetitions=BOOTSTRAP_REPETITIONS) -> dict:
    if repetitions < 100:
        raise ValueError("Use at least 100 bootstrap repetitions")
    started=time.time()
    processed_meta, series, _=load_processed(input_db)
    decision_dates=load_decision_dates(decision_panel_db,processed_meta)
    raw=_feature_and_target(series,decision_dates,decision_panel_db)
    panel=build_model_panel(raw)
    pred,folds=run_walk_forward(panel)
    daily=evaluate(pred)
    inference=paired_inference(daily,pd.DatetimeIndex(pd.to_datetime(decision_dates)),repetitions)
    annual=annual_summary(daily)
    valid=pred.loc[pred["score_ridge"].notna()]
    meta={
        "experiment":"H1 pooled Ridge H20",
        "processing_version":processed_meta.get("processing_version"),
        "source_inventory_fingerprint":processed_meta.get("source_inventory_fingerprint"),
        "decision_calendar_n":len(decision_dates),"eligible_dates":int(panel["decision_date"].nunique()),
        "fold_count":len(folds),"successful_folds":int(folds["status"].eq("OK").sum()),
        "prediction_dates":int(valid["decision_date"].nunique()),"prediction_rows":len(valid),
        "rank_ic_dates":int(daily["rank_ic_delta"].count()),"top5_common_dates":int(daily["top5_all_delta"].count()),
        "features":list(FEATURES),"target":"within-date H20 future-return percentile rank",
        "rank_formula":"(average_rank - 1) / 9","horizon":HORIZON,"model":"Ridge",
        "alpha":ALPHA,"fit_intercept":True,"x_scaler":"StandardScaler, train only",
        "target_scaler":"StandardScaler, train only, inverse transform OOS",
        "minimum_train_years":MIN_TRAIN_YEARS,"minimum_train_dates":MIN_TRAIN_DATES,
        "bootstrap_block_calendar_days":BOOTSTRAP_BLOCK,"bootstrap_repetitions":repetitions,
        "bootstrap_seed_base":SEED,"bootstrap_seeds":{"rank_ic_delta":SEED+1,"top5_all_delta":SEED+2},
        "holm_family_size":4,"holm_status":"PENDING_LOGREG_RIDGE_COMBINED",
        "run_timestamp_utc":pd.Timestamp.now(tz="UTC").isoformat(),
        "runtime_seconds":round(time.time()-started,3),
        "inference_status":"FULL_FROZEN_INFERENCE" if repetitions==BOOTSTRAP_REPETITIONS else "SMOKE_NON_INFERENTIAL",
    }
    output_dir.mkdir(parents=True,exist_ok=True)
    panel.to_csv(output_dir/"feature_target_panel.csv",index=False)
    pred.to_csv(output_dir/"oos_predictions.csv",index=False)
    daily.to_csv(output_dir/"daily_metrics.csv",index=False)
    folds.to_csv(output_dir/"fold_diagnostics.csv",index=False)
    annual.to_csv(output_dir/"annual_metrics.csv",index=False)
    inference.to_csv(output_dir/"inference.csv",index=False)
    (output_dir/"run_metadata.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    report_path.parent.mkdir(parents=True,exist_ok=True)
    report_path.write_text(render_report(pred,folds,daily,annual,inference,meta),encoding="utf-8")
    return meta


def main():
    parser=argparse.ArgumentParser(description="H1 pooled Ridge H20 OOS challenger")
    parser.add_argument("--input-db",type=Path,default=DEFAULT_DB)
    parser.add_argument("--decision-panel-db",type=Path,default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir",type=Path,default=DEFAULT_OUT)
    parser.add_argument("--report",type=Path,default=DEFAULT_REPORT)
    parser.add_argument("--bootstrap-repetitions",type=int,default=BOOTSTRAP_REPETITIONS)
    args=parser.parse_args()
    meta=run(args.input_db,args.decision_panel_db,args.output_dir,args.report,args.bootstrap_repetitions)
    print(json.dumps(meta,indent=2))


if __name__=="__main__":
    main()
