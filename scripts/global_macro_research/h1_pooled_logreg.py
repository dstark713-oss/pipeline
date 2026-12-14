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
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss
from sklearn.preprocessing import StandardScaler

from .h1_pooled_rs import BOOTSTRAP_BLOCK, BOOTSTRAP_REPETITIONS, _feature_and_target, block_bootstrap_mean
from .volatility.data import ASSETS, ASSET_IDS, DEFAULT_DB, DEFAULT_DECISION_DB, load_decision_dates, load_processed

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "h1_pooled_logreg"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage1_h1_pooled_logreg_report.md"
FEATURES = ("rs20_rank", "rs60_rank")
HORIZON = 20
MIN_TRAIN_YEARS = 5
MIN_TRAIN_DATES = 800
C = 10.0
MAX_ITER = 1000
TOL = 1e-8
SEED = 20261215
HOLM_FAMILY_SIZE = 4
CLASSES = {
    "IMOEX": "Equities", "NASDAQ100": "Equities", "SP500": "Equities",
    "BTC": "Crypto", "ETH": "Crypto", "BRENT": "Commodities",
    "COPPER": "Commodities", "GOLD": "Commodities",
    "RGBI": "Singleton", "CNYRUB": "Singleton",
}


def percentile_rank(values: np.ndarray) -> np.ndarray:
    values = np.asarray(values, dtype=float)
    if values.ndim != 1 or len(values) != 10 or not np.isfinite(values).all():
        raise ValueError("Expected ten finite values in one cross-section")
    return (rankdata(values, method="average") - 1.0) / 9.0


def cutoff_tie(values: np.ndarray) -> bool:
    order = np.argsort(-np.asarray(values, dtype=float), kind="mergesort")
    return bool(np.isclose(values[order[4]], values[order[5]], rtol=1e-12, atol=1e-14))


def build_model_panel(raw: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for date, original in raw.groupby("decision_date", sort=True):
        g = original.set_index("instrument_id").reindex(ASSET_IDS)
        if g.index.has_duplicates:
            continue
        a = g["rs20"].to_numpy(float)
        b = g["rs60"].to_numpy(float)
        y = g["future_return_h20"].to_numpy(float)
        ok = g["feature_eligible"].fillna(False).to_numpy(bool)
        ends = pd.to_datetime(g["target_end_close_date_h20"], errors="coerce")
        if not (len(g) == 10 and ok.all() and np.isfinite(a).all()
                and np.isfinite(b).all() and np.isfinite(y).all() and ends.notna().all()):
            continue
        tied = cutoff_tie(y)
        labels = np.full(10, np.nan)
        if not tied:
            order = np.argsort(-y, kind="mergesort")
            labels[order[:5]] = 1.0
            labels[order[5:]] = 0.0
        ra, rb, ry = percentile_rank(a), percentile_rank(b), percentile_rank(y)
        max_end = ends.max()
        for i, iid in enumerate(ASSET_IDS):
            name = next(k for k, v in ASSETS.items() if v == iid)
            rows.append({
                "decision_date": pd.Timestamp(date), "instrument_id": iid,
                "asset_label": name, "asset_class": CLASSES[name],
                "source_close_date": g.iloc[i]["source_close_date"],
                "target_end_close_date_h20": ends.iloc[i],
                "max_target_end_close_date_h20": max_end,
                "rs20": a[i], "rs60": b[i],
                "rs20_rank": ra[i], "rs60_rank": rb[i],
                "future_return_h20": y[i], "future_h20_rank": ry[i],
                "target_top5": labels[i], "future_top5_cutoff_tie": tied,
            })
    if not rows:
        raise RuntimeError("No complete ten-instrument H20 cross-sections with both RS features")
    out = pd.DataFrame(rows)
    for col in ("decision_date", "target_end_close_date_h20", "max_target_end_close_date_h20"):
        out[col] = pd.to_datetime(out[col])
    return out.sort_values(["decision_date", "instrument_id"]).reset_index(drop=True)


def training_dates_for_month(panel: pd.DataFrame, month_start: pd.Timestamp) -> pd.DataFrame:
    date_level = panel.groupby("decision_date").agg(
        max_end=("max_target_end_close_date_h20", "max"),
        label_ok=("target_top5", lambda x: bool(x.notna().all())),
    )
    dates = date_level.index[
        (date_level.index < month_start)
        & (date_level["max_end"] < month_start)
        & date_level["label_ok"]
    ]
    return panel.loc[panel["decision_date"].isin(dates)].copy()


def new_model(c_value: float) -> LogisticRegression:
    return LogisticRegression(
        penalty="l2", C=c_value, solver="lbfgs", fit_intercept=True,
        class_weight=None, max_iter=MAX_ITER, tol=TOL,
    )


def run_walk_forward(panel: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    predictions, folds = [], []
    dates = pd.DatetimeIndex(panel["decision_date"].drop_duplicates().sort_values())
    periods = sorted({d.to_period("M") for d in dates})
    for period in periods:
        month_start = pd.Timestamp(period.start_time).normalize()
        oos_dates = dates[dates.to_period("M") == period]
        train = training_dates_for_month(panel, month_start)
        train_dates = pd.DatetimeIndex(train["decision_date"].drop_duplicates().sort_values())
        prevalence = float(train["target_top5"].mean()) if not train.empty else np.nan
        status, reason = "OK", ""
        if len(train_dates) < MIN_TRAIN_DATES:
            status, reason = "INSUFFICIENT_TRAIN_DATES", f"{len(train_dates)} < {MIN_TRAIN_DATES}"
        elif train_dates.min() > month_start - pd.DateOffset(years=MIN_TRAIN_YEARS):
            status, reason = "INSUFFICIENT_TRAIN_HISTORY", "Less than five calendar years"
        scaler = model = control_model = None
        control_status, control_reason = status, reason
        if status == "OK":
            scaler = StandardScaler()
            x = scaler.fit_transform(train.loc[:, FEATURES].to_numpy(float))
            y = train["target_top5"].to_numpy(int)
            model = new_model(C)
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always", ConvergenceWarning)
                model.fit(x, y)
            convergence = [str(w.message) for w in caught if issubclass(w.category, ConvergenceWarning)]
            if convergence:
                status, reason = "CONVERGENCE_WARNING", " | ".join(convergence)
            control_model = new_model(1.0)
            with warnings.catch_warnings(record=True) as caught_control:
                warnings.simplefilter("always", ConvergenceWarning)
                control_model.fit(x, y)
            control_convergence = [str(w.message) for w in caught_control if issubclass(w.category, ConvergenceWarning)]
            if control_convergence:
                control_status = "CONVERGENCE_WARNING"
                control_reason = " | ".join(control_convergence)
        folds.append({
            "fold_month": str(period), "oos_dates": len(oos_dates),
            "train_dates": len(train_dates), "train_rows": len(train),
            "train_start": train_dates.min().date().isoformat() if len(train_dates) else None,
            "train_end": train_dates.max().date().isoformat() if len(train_dates) else None,
            "train_prevalence": prevalence, "status": status, "reason": reason,
            "control_status_c1": control_status, "control_reason_c1": control_reason,
            "coef_rs20_rank": float(model.coef_[0, 0]) if status == "OK" else np.nan,
            "coef_rs60_rank": float(model.coef_[0, 1]) if status == "OK" else np.nan,
            "intercept": float(model.intercept_[0]) if status == "OK" else np.nan,
            "n_iter": int(model.n_iter_[0]) if status == "OK" else np.nan,
            "control_coef_rs20_rank_c1": float(control_model.coef_[0, 0]) if control_model is not None and control_status == "OK" else np.nan,
            "control_coef_rs60_rank_c1": float(control_model.coef_[0, 1]) if control_model is not None and control_status == "OK" else np.nan,
            "control_intercept_c1": float(control_model.intercept_[0]) if control_model is not None and control_status == "OK" else np.nan,
            "control_n_iter_c1": int(control_model.n_iter_[0]) if control_model is not None and control_status == "OK" else np.nan,
        })
        for date in oos_dates:
            cross = panel.loc[panel["decision_date"].eq(date)].copy()
            x_oos = scaler.transform(cross.loc[:, FEATURES].to_numpy(float)) if scaler is not None else None
            prob = model.predict_proba(x_oos)[:, 1] if status == "OK" else np.full(len(cross), np.nan)
            prob_c1 = (control_model.predict_proba(x_oos)[:, 1]
                       if control_model is not None and control_status == "OK" else np.full(len(cross), np.nan))
            cross["fold_month"] = str(period)
            cross["fold_status"] = status
            cross["control_status_c1"] = control_status
            cross["train_dates"] = len(train_dates)
            cross["train_prevalence"] = prevalence
            cross["score_logreg"] = prob
            cross["score_logreg_c1"] = prob_c1
            predictions.append(cross)
    if not predictions:
        raise RuntimeError("Walk-forward produced no OOS rows")
    return pd.concat(predictions, ignore_index=True), pd.DataFrame(folds)


def top5_metrics(scores: np.ndarray, actual: np.ndarray) -> tuple[bool, float, float]:
    tied = cutoff_tie(scores)
    if tied:
        return True, np.nan, np.nan
    order = np.argsort(-scores, kind="mergesort")
    top = float(np.mean(actual[order[:5]]))
    bottom = float(np.mean(actual[order[5:]]))
    return False, top - float(np.mean(actual)), top - bottom


def evaluate(pred: pd.DataFrame) -> tuple[pd.DataFrame, dict, pd.DataFrame, pd.DataFrame]:
    valid = pred.loc[pred["score_logreg"].notna()].copy()
    rows = []
    for date, raw in valid.groupby("decision_date", sort=True):
        g = raw.set_index("instrument_id").reindex(ASSET_IDS)
        y = g["future_return_h20"].to_numpy(float)
        p = g["score_logreg"].to_numpy(float)
        rs = g["rs20"].to_numpy(float)
        if not (np.isfinite(y).all() and np.isfinite(p).all() and np.isfinite(rs).all()):
            continue
        tie_p, p_all, p_bottom = top5_metrics(p, y)
        tie_rs, rs_all, rs_bottom = top5_metrics(rs, y)
        common = not tie_p and not tie_rs
        labels = g["target_top5"].to_numpy(float)
        hit_rate = np.nan
        if not tie_p and np.isfinite(labels).all():
            top_order = np.argsort(-p, kind="mergesort")[:5]
            hit_rate = float(np.mean(labels[top_order]))
        rows.append({
            "decision_date": pd.Timestamp(date),
            "rank_ic_logreg": float(spearmanr(p, y).statistic),
            "rank_ic_rs20": float(spearmanr(rs, y).statistic),
            "rank_ic_delta": float(spearmanr(p, y).statistic - spearmanr(rs, y).statistic),
            "logreg_cutoff_tie": tie_p, "rs20_cutoff_tie": tie_rs,
            "top5_common_eligible": common,
            "top5_all_logreg": p_all if common else np.nan,
            "top5_all_rs20": rs_all if common else np.nan,
            "top5_all_delta": p_all - rs_all if common else np.nan,
            "top5_bottom_logreg": p_bottom if common else np.nan,
            "top5_bottom_rs20": rs_bottom if common else np.nan,
            "top5_bottom_delta": p_bottom - rs_bottom if common else np.nan,
            "top5_future_top_half_hit_rate": hit_rate,
        })
    daily = pd.DataFrame(rows)
    if daily.empty:
        raise RuntimeError("No valid OOS LogReg predictions available")
    binary = valid.loc[valid["target_top5"].notna()]
    if binary.empty:
        proper = {"n_dates": 0, "n_rows": 0, "logloss_model": np.nan,
                  "logloss_baseline": np.nan, "brier_model": np.nan, "brier_baseline": np.nan}
    else:
        y = binary["target_top5"].to_numpy(int)
        p = binary["score_logreg"].to_numpy(float)
        base = binary["train_prevalence"].to_numpy(float)
        proper = {
            "n_dates": int(binary["decision_date"].nunique()), "n_rows": len(binary),
            "logloss_model": float(log_loss(y, p, labels=[0, 1])),
            "logloss_baseline": float(log_loss(y, base, labels=[0, 1])),
            "brier_model": float(brier_score_loss(y, p)),
            "brier_baseline": float(np.mean((base - y) ** 2)),
        }
    instrument_rows = []
    selection_counts = {iid: 0 for iid in ASSET_IDS}
    selection_denominators = {iid: 0 for iid in ASSET_IDS}
    for _, raw_group in valid.groupby("decision_date", sort=True):
        cross = raw_group.set_index("instrument_id").reindex(ASSET_IDS)
        scores = cross["score_logreg"].to_numpy(float)
        if cutoff_tie(scores):
            continue
        selected_order = np.argsort(-scores, kind="mergesort")
        selected_ids = {ASSET_IDS[i] for i in selected_order[:5]}
        for iid in ASSET_IDS:
            selection_denominators[iid] += 1
            selection_counts[iid] += int(iid in selected_ids)
    for iid in ASSET_IDS:
        name = next(k for k, v in ASSETS.items() if v == iid)
        denom = selection_denominators[iid]
        instrument_rows.append({
            "instrument_id": iid, "asset_label": name, "asset_class": CLASSES[name],
            "oos_dates": int(valid.loc[valid["instrument_id"].eq(iid), "decision_date"].nunique()),
            "unique_cutoff_dates": denom,
            "top5_selection_frequency_diagnostic": selection_counts[iid] / denom if denom else np.nan,
        })
    instrument = pd.DataFrame(instrument_rows)
    class_diagnostics = instrument.groupby("asset_class", sort=True).agg(
        instruments=("instrument_id", "count"),
        mean_top5_selection_frequency=("top5_selection_frequency_diagnostic", "mean"),
        min_top5_selection_frequency=("top5_selection_frequency_diagnostic", "min"),
        max_top5_selection_frequency=("top5_selection_frequency_diagnostic", "max"),
    ).reset_index()
    return daily, proper, instrument, class_diagnostics


def paired_inference(daily: pd.DataFrame, timeline: pd.DatetimeIndex, repetitions: int) -> pd.DataFrame:
    rows = []
    for metric, label, offset in (
        ("rank_ic_delta", "Rank IC improvement vs simple RS20", 1),
        ("top5_all_delta", "Top5-All improvement vs simple RS20", 2),
    ):
        values = np.full(len(timeline), np.nan)
        indexed = daily.set_index("decision_date")[metric]
        positions = timeline.get_indexer(indexed.index)
        ok = positions >= 0
        values[positions[ok]] = indexed.to_numpy(float)[ok]
        result = block_bootstrap_mean(
            values, repetitions=repetitions, block=BOOTSTRAP_BLOCK, seed=SEED + offset
        )
        rows.append({
            "metric": metric, "metric_label": label, **result,
            "minimum_coverage_pass": bool(result["n"] >= 800),
            "bootstrap_seed": SEED + offset,
            "holm_family_size": HOLM_FAMILY_SIZE, "holm_status": "PENDING_RIDGE_RESULTS",
        })
    return pd.DataFrame(rows)


def sensitivity_diagnostics(pred: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    rows = []
    valid = pred.loc[pred["score_logreg"].notna() & pred["score_logreg_c1"].notna()]
    for date, raw in valid.groupby("decision_date", sort=True):
        g = raw.set_index("instrument_id").reindex(ASSET_IDS)
        primary = g["score_logreg"].to_numpy(float)
        control = g["score_logreg_c1"].to_numpy(float)
        actual = g["future_return_h20"].to_numpy(float)
        primary_tie, _, _ = top5_metrics(primary, actual)
        control_tie, _, _ = top5_metrics(control, actual)
        row = {
            "decision_date": pd.Timestamp(date),
            "score_rank_correlation_c1_vs_c10": float(spearmanr(control, primary).statistic),
            "top5_comparable": not primary_tie and not control_tie,
            "top5_overlap_count": np.nan,
            "top5_jaccard": np.nan,
        }
        if not primary_tie and not control_tie:
            p_top = set(np.argsort(-primary, kind="mergesort")[:5])
            c_top = set(np.argsort(-control, kind="mergesort")[:5])
            overlap = len(p_top & c_top)
            row["top5_overlap_count"] = overlap
            row["top5_jaccard"] = overlap / len(p_top | c_top)
        rows.append(row)
    daily = pd.DataFrame(rows)
    summary = {
        "common_prediction_dates": int(len(daily)),
        "mean_score_rank_correlation": float(daily["score_rank_correlation_c1_vs_c10"].mean()) if len(daily) else np.nan,
        "median_score_rank_correlation": float(daily["score_rank_correlation_c1_vs_c10"].median()) if len(daily) else np.nan,
        "top5_comparable_dates": int(daily["top5_comparable"].sum()) if len(daily) else 0,
        "mean_top5_overlap_count": float(daily["top5_overlap_count"].mean()) if len(daily) and daily["top5_overlap_count"].notna().any() else np.nan,
        "mean_top5_jaccard": float(daily["top5_jaccard"].mean()) if len(daily) and daily["top5_jaccard"].notna().any() else np.nan,
        "interpretation": "Descriptive sensitivity control only; C=1 is not a challenger and is not included in selector inputs or the confirmatory test family.",
    }
    return daily, summary


def annual_summary(daily: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for year, g in daily.assign(year=daily["decision_date"].dt.year).groupby("year", sort=True):
        row = {"year": int(year), "rank_ic_dates": int(g["rank_ic_delta"].count()),
               "top5_common_dates": int(g["top5_all_delta"].count())}
        for col in ("rank_ic_logreg", "rank_ic_rs20", "rank_ic_delta",
                    "top5_all_logreg", "top5_all_rs20", "top5_all_delta",
                    "top5_bottom_logreg", "top5_bottom_rs20", "top5_bottom_delta",
                    "top5_future_top_half_hit_rate"):
            row[f"mean_{col}"] = float(g[col].mean())
        rows.append(row)
    return pd.DataFrame(rows)


def md_table(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "_No rows._"
    headers = list(frame.columns)
    body = []
    for row in frame.itertuples(index=False, name=None):
        body.append([("" if pd.isna(v) else f"{v:.6g}" if isinstance(v, (float, np.floating))
                      else str(v).replace("|", "\\|")) for v in row])
    widths = [max(len(str(headers[i])), *(len(r[i]) for r in body)) for i in range(len(headers))]
    return "\n".join(
        ["| " + " | ".join(str(headers[i]).ljust(widths[i]) for i in range(len(headers))) + " |",
         "| " + " | ".join("-" * widths[i] for i in range(len(headers))) + " |"]
        + ["| " + " | ".join(r[i].ljust(widths[i]) for i in range(len(headers))) + " |" for r in body]
    )


def render_report(pred, folds, daily, proper, instrument, class_diagnostics, annual, inference, meta) -> str:
    return "\n".join([
        "# H1 pooled Logistic Regression — H20 OOS challenger", "",
        f"**Run timestamp UTC:** {meta['run_timestamp_utc']}",
        f"**Inference status:** {meta['inference_status']}", "",
        "## Frozen model specification", "",
        "- Fixed ten-instrument pooled inter-class universe; H20 only.",
        "- Features: RS20_rank and RS60_rank; within-date ascending average percentile rank = (average_rank - 1) / 9.",
        "- Binary target: realized H20 top-five membership. Entire date excluded from fitting and proper scoring when fifth/sixth realized-return cutoff is tied.",
        "- Primary pooled Logistic Regression: L2 penalty, C=10, common coefficients, fit_intercept=True, class_weight=None.",
        "- C=1 is run on identical folds as a descriptive regularization-sensitivity control only; it is not a challenger or Selector input.",
        "- StandardScaler fitted only on training rows.",
        "- Solver lbfgs; max_iter=1000; tol=1e-8. Convergence-warning folds emit no predictions.",
        "- Monthly expanding WF; at least five calendar years and 800 eligible training dates.",
        "- Training H20 labels must mature strictly before the first calendar day of each OOS month.",
        "- No tuning, feature expansion, class-specific models, ticker identifiers or portfolio metrics.", "",
        "## Coverage", "",
        f"- Complete feature/target dates: {meta['eligible_dates']:,}",
        f"- Monthly folds: {meta['fold_count']:,}; successful: {meta['successful_folds']:,}",
        f"- OOS prediction dates: {meta['prediction_dates']:,}; instrument rows: {meta['prediction_rows']:,}", "",
        "### Fold diagnostics", "",
        md_table(folds[["fold_month", "oos_dates", "train_dates", "train_rows", "train_start",
                        "train_end", "train_prevalence", "status", "n_iter",
                        "coef_rs20_rank", "coef_rs60_rank", "intercept"]]), "",
        "## Proper-scoring diagnostics", "",
        f"- Dates / rows: {proper['n_dates']:,} / {proper['n_rows']:,}.",
        f"- LogLoss model / fold-prevalence baseline: {proper['logloss_model']:.6g} / {proper['logloss_baseline']:.6g}.",
        f"- Brier model / fold-prevalence baseline: {proper['brier_model']:.6g} / {proper['brier_baseline']:.6g}.",
        "- These diagnostics do not replace the incremental ranking gate.", "",
        "## Paired ranking comparison vs frozen simple RS20", "",
        f"- Rank IC common dates: {meta['rank_ic_common_dates']:,}.",
        f"- Top5 common dates: {meta['top5_common_dates']:,}.", "",
        md_table(inference[["metric_label", "n", "mean", "ci95_low", "ci95_high",
                            "p_one_sided", "minimum_coverage_pass", "holm_status"]]), "",
        "Inference: circular moving-block bootstrap over the complete canonical decision calendar; block=40 calendar days; 9,999 repetitions; seed base=20261215. Holm family size is four (LogReg/Ridge x Rank IC/Top5-All). Adjustment is pending Ridge results; p-values here are interim and unadjusted.", "",
        "### C=1 regularization sensitivity control", "",
        f"- Dates with both configurations: {meta['sensitivity']['common_prediction_dates']:,}.",
        f"- Mean / median cross-sectional score-rank correlation (C=1 vs C=10): {meta['sensitivity']['mean_score_rank_correlation']:.6g} / {meta['sensitivity']['median_score_rank_correlation']:.6g}.",
        f"- Dates with unique Top-5 cutoffs for both: {meta['sensitivity']['top5_comparable_dates']:,}.",
        f"- Mean Top-5 overlap / Jaccard: {meta['sensitivity']['mean_top5_overlap_count']:.6g} / {meta['sensitivity']['mean_top5_jaccard']:.6g}.",
        "- Descriptive sensitivity only; not a second candidate or an extra confirmatory test.", "",
        "### Annual diagnostics", "", md_table(annual), "",
        "### Instrument selection diagnostics", "", md_table(instrument), "",
        "### Class-level selection diagnostics", "", md_table(class_diagnostics), "",
        "## Interpretation boundary", "",
        "This is an OOS model-component evaluation, not an untouched holdout, portfolio backtest or executable P&L. Advancement requires positive paired improvement in both Rank IC and Top5-All, lower bounds of both two-sided 95% CIs above zero, Holm-adjusted one-sided p<0.05 across the full four-test family after Ridge is run, and no severe temporal/class/instrument instability.", "",
        "No Sharpe, Sortino, CAGR, MDD, equity curve, turnover, sizing, execution costs or portfolio weights are calculated.", "",
        "Files: feature_target_panel.csv, oos_predictions.csv, daily_metrics.csv, fold_diagnostics.csv, annual_metrics.csv, instrument_diagnostics.csv, class_diagnostics.csv, sensitivity_daily.csv, sensitivity_summary.json, inference.csv, proper_scoring.json, run_metadata.json.", "",
        "Committing code does not imply local tests or SQLite execution have run.", ""
    ])


def run(input_db=DEFAULT_DB, decision_panel_db=DEFAULT_DECISION_DB, output_dir=DEFAULT_OUT,
        report_path=DEFAULT_REPORT, repetitions=BOOTSTRAP_REPETITIONS) -> dict:
    if repetitions < 100:
        raise ValueError("Use at least 100 bootstrap repetitions")
    started = time.time()
    processed_meta, series, _ = load_processed(input_db)
    decision_dates = load_decision_dates(decision_panel_db, processed_meta)
    raw = _feature_and_target(series, decision_dates, decision_panel_db)
    panel = build_model_panel(raw)
    pred, folds = run_walk_forward(panel)
    daily, proper, instrument, class_diagnostics = evaluate(pred)
    sensitivity_daily, sensitivity = sensitivity_diagnostics(pred)
    inference = paired_inference(daily, pd.DatetimeIndex(pd.to_datetime(decision_dates)), repetitions)
    annual = annual_summary(daily)
    pred_valid = pred.loc[pred["score_logreg"].notna()]
    meta = {
        "experiment": "H1 pooled Logistic Regression H20",
        "processing_version": processed_meta.get("processing_version"),
        "source_inventory_fingerprint": processed_meta.get("source_inventory_fingerprint"),
        "decision_calendar_n": len(decision_dates), "eligible_dates": int(panel["decision_date"].nunique()),
        "fold_count": len(folds), "successful_folds": int(folds["status"].eq("OK").sum()),
        "prediction_dates": int(pred_valid["decision_date"].nunique()), "prediction_rows": len(pred_valid),
        "sensitivity": sensitivity,
        "rank_ic_common_dates": int(daily["rank_ic_delta"].count()),
        "top5_common_dates": int(daily["top5_all_delta"].count()),
        "features": list(FEATURES), "rank_formula": "(average_rank - 1) / 9",
        "horizon": HORIZON, "penalty": "l2", "C": C, "sensitivity_control_C": 1.0, "solver": "lbfgs",
        "fit_intercept": True, "class_weight": None, "max_iter": MAX_ITER, "tol": TOL,
        "scaler": "StandardScaler, fit on train only", "minimum_train_years": MIN_TRAIN_YEARS,
        "minimum_train_dates": MIN_TRAIN_DATES, "bootstrap_block_calendar_days": BOOTSTRAP_BLOCK,
        "bootstrap_repetitions": repetitions, "bootstrap_seed_base": SEED,
        "bootstrap_seeds": {"rank_ic_delta": SEED + 1, "top5_all_delta": SEED + 2},
        "holm_family_size": HOLM_FAMILY_SIZE, "holm_status": "PENDING_RIDGE_RESULTS",
        "run_timestamp_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "runtime_seconds": round(time.time() - started, 3),
        "inference_status": "FULL_FROZEN_INFERENCE" if repetitions == BOOTSTRAP_REPETITIONS else "SMOKE_NON_INFERENTIAL",
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    panel.to_csv(output_dir / "feature_target_panel.csv", index=False)
    pred.to_csv(output_dir / "oos_predictions.csv", index=False)
    daily.to_csv(output_dir / "daily_metrics.csv", index=False)
    folds.to_csv(output_dir / "fold_diagnostics.csv", index=False)
    annual.to_csv(output_dir / "annual_metrics.csv", index=False)
    instrument.to_csv(output_dir / "instrument_diagnostics.csv", index=False)
    class_diagnostics.to_csv(output_dir / "class_diagnostics.csv", index=False)
    sensitivity_daily.to_csv(output_dir / "sensitivity_daily.csv", index=False)
    (output_dir / "sensitivity_summary.json").write_text(json.dumps(sensitivity, indent=2), encoding="utf-8")
    inference.to_csv(output_dir / "inference.csv", index=False)
    (output_dir / "proper_scoring.json").write_text(json.dumps(proper, indent=2), encoding="utf-8")
    (output_dir / "run_metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(render_report(pred, folds, daily, proper, instrument, class_diagnostics, annual, inference, meta), encoding="utf-8")
    return meta


def main():
    parser = argparse.ArgumentParser(description="H1 pooled Logistic Regression H20 OOS challenger")
    parser.add_argument("--input-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--bootstrap-repetitions", type=int, default=BOOTSTRAP_REPETITIONS)
    args = parser.parse_args()
    print(json.dumps(run(args.input_db, args.decision_panel_db, args.output_dir, args.report,
                         args.bootstrap_repetitions), indent=2))


if __name__ == "__main__":
    main()
