from __future__ import annotations

import argparse
import json
from contextlib import closing
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage2_batch4_data_gate import (
    DEFAULT_JSON as DEFAULT_GATE,
    DEFAULT_PANEL,
    DEFAULT_PROCESSED,
    MAX_FEATURE_AGE_DAYS,
    MIN_TRAIN,
    REQUIRED,
    TARGET,
    common_source_intervals,
    forward_target,
    load_series,
    metadata,
    prior_index,
    readonly,
    trailing_return,
)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data/gm_dataset/stage2_batch4/p4"
REPORT = ROOT / "docs/research/global_macro_trading/reports/stage2_batch4_p4_results.md"
HORIZONS = (5, 20)
OWN_HISTORY = (1, 5, 20)
BOOTSTRAP_REPS = 9999
BOOTSTRAP_BLOCK_DAYS = 40
BOOTSTRAP_SEED = 29
MDE = 0.01
EXPECTED_GATE_STATUS = "PASS"
FEATURES_BASE = ["rgbi_trailing_h1", "rgbi_trailing_h5", "rgbi_trailing_h20",
                 "brent_return", "cnyrub_return"]
FEATURES_EXT = FEATURES_BASE + ["imoex_residual"]


def load_inputs(processed_path: Path, panel_path: Path):
    with closing(readonly(processed_path)) as conn:
        pm = metadata(conn)
        ids = {r[0] for r in conn.execute("SELECT instrument_id FROM instruments")}
        missing = sorted(set(REQUIRED) - ids)
        if missing:
            raise RuntimeError(f"Required instruments missing: {missing}")
        series = {iid: load_series(conn, iid) for iid in REQUIRED}
    with closing(readonly(panel_path)) as conn:
        dm = metadata(conn)
        decisions = [r[0] for r in conn.execute(
            "SELECT decision_date FROM decision_points ORDER BY decision_date"
        )]
    if not decisions:
        raise RuntimeError("Decision calendar is empty.")
    if pm.get("processing_version") != dm.get("source_processing_version"):
        raise RuntimeError("Processed/panel processing_version mismatch.")
    for key in ("sample_upper_bound_inclusive", "source_inventory_fingerprint"):
        if not pm.get(key) or pm.get(key) != dm.get(key):
            raise RuntimeError(f"Processed/panel lineage mismatch: {key}.")
    return pm, dm, series, decisions


def validate_gate(gate_path: Path, processed_meta: dict, panel_meta: dict) -> dict:
    if not gate_path.exists():
        raise RuntimeError(f"Focused P4 Data Gate JSON not found: {gate_path}")
    gate = json.loads(gate_path.read_text(encoding="utf-8"))
    if gate.get("gate_status") != EXPECTED_GATE_STATUS:
        raise RuntimeError(
            f"P4 Data Gate must be manually reviewed and set to PASS; "
            f"current status={gate.get('gate_status')!r}."
        )
    if gate.get("required_instruments") != list(REQUIRED):
        raise RuntimeError("P4 Data Gate instrument universe differs from frozen scope.")
    gate_pm = gate.get("processed_metadata", {})
    gate_dm = gate.get("decision_panel_metadata", {})
    for key in ("processing_version", "sample_upper_bound_inclusive", "source_inventory_fingerprint"):
        if gate_pm.get(key) != processed_meta.get(key):
            raise RuntimeError(f"P4 Data Gate processed lineage differs from current database: {key}.")
    for key in ("source_processing_version", "sample_upper_bound_inclusive", "source_inventory_fingerprint"):
        if gate_dm.get(key) != panel_meta.get(key):
            raise RuntimeError(f"P4 Data Gate decision-panel lineage differs from current database: {key}.")
    checks = gate.get("automatic_checks")
    if not isinstance(checks, dict) or not checks or not all(checks.values()):
        raise RuntimeError("P4 Data Gate automatic checks are missing or failed; refusing experiment.")
    return gate


def build_residuals(common: list[dict], min_train: int = MIN_TRAIN) -> list[dict]:
    """One-step-ahead expanding OLS residual; coefficients use strictly prior intervals."""
    if min_train < 1:
        raise ValueError("min_train must be positive.")
    out = []
    y = np.asarray([r["imoex_return"] for r in common], dtype=float)
    x = np.asarray([[r["brent_return"], r["cnyrub_return"]] for r in common], dtype=float)
    for i, row in enumerate(common):
        prior_y, prior_x = y[:i], x[:i]
        residual = np.nan
        if i >= min_train and np.isfinite(prior_y).all() and np.isfinite(prior_x).all():
            design = np.column_stack([np.ones(i), prior_x])
            beta, *_ = np.linalg.lstsq(design, prior_y, rcond=None)
            residual = float(y[i] - np.dot(np.r_[1.0, x[i]], beta))
        out.append({
            "interval_start": row["start"],
            "interval_end": row["end"],
            "imoex_return": float(y[i]),
            "brent_return": float(x[i, 0]),
            "cnyrub_return": float(x[i, 1]),
            "imoex_residual": residual,
            "residual_training_n": i,
            "residual_ready": bool(np.isfinite(residual)),
        })
    return out


def build_feature_target_panel(series: dict[str, dict], decisions: list[str],
                               min_train: int = MIN_TRAIN) -> tuple[pd.DataFrame, dict]:
    source_ids = ("IMOEX", "BRENT_FUT_YAHOO", "CNYRUB_TOM")
    source_series = {iid: series[iid] for iid in source_ids}
    common = common_source_intervals(source_series)
    residual_rows = build_residuals(common, min_train=min_train)
    residual_by_end = {r["interval_end"]: r for r in residual_rows}
    common_ends = sorted(residual_by_end)
    rgbi = series[TARGET]
    rows = []
    exclusions = {
        "no_prior_common_interval": 0,
        "stale_source_interval": 0,
        "stale_rgbi_history": 0,
        "residual_not_ready": 0,
        "invalid_rgbi_own_history": 0,
        "invalid_h5_target": 0,
        "invalid_h20_target": 0,
    }
    for decision in decisions:
        d = pd.Timestamp(decision)
        prior_ends = [end for end in common_ends if end < d]
        if not prior_ends:
            exclusions["no_prior_common_interval"] += 1
            continue
        source = residual_by_end[prior_ends[-1]]
        source_age = int((d - source["interval_end"]).days)
        if source_age > MAX_FEATURE_AGE_DAYS:
            exclusions["stale_source_interval"] += 1
            continue
        rgbi_idx = prior_index(rgbi, decision)
        if rgbi_idx < 0:
            exclusions["stale_rgbi_history"] += 1
            continue
        rgbi_age = int((d - rgbi["dates"][rgbi_idx]).days)
        if rgbi_age > MAX_FEATURE_AGE_DAYS:
            exclusions["stale_rgbi_history"] += 1
            continue
        if not source["residual_ready"]:
            exclusions["residual_not_ready"] += 1
            continue
        own = {h: trailing_return(rgbi, decision, h) for h in OWN_HISTORY}
        if not all(np.isfinite(v) for v in own.values()):
            exclusions["invalid_rgbi_own_history"] += 1
            continue
        targets = {h: forward_target(rgbi, decision, h) for h in HORIZONS}
        if not np.isfinite(targets[5][0]):
            exclusions["invalid_h5_target"] += 1
        if not np.isfinite(targets[20][0]):
            exclusions["invalid_h20_target"] += 1
        rows.append({
            "decision_date": pd.Timestamp(decision),
            "source_interval_start": source["interval_start"],
            "source_interval_end": source["interval_end"],
            "source_feature_age_days": source_age,
            "rgbi_observation_age_days": rgbi_age,
            "residual_training_n": source["residual_training_n"],
            "imoex_residual": source["imoex_residual"],
            "brent_return": source["brent_return"],
            "cnyrub_return": source["cnyrub_return"],
            "rgbi_trailing_h1": own[1],
            "rgbi_trailing_h5": own[5],
            "rgbi_trailing_h20": own[20],
            "target_h5": targets[5][0],
            "target_end_h5": pd.Timestamp(targets[5][1]) if targets[5][1] else pd.NaT,
            "target_h20": targets[20][0],
            "target_end_h20": pd.Timestamp(targets[20][1]) if targets[20][1] else pd.NaT,
        })
    panel = pd.DataFrame(rows)
    if panel.empty:
        raise RuntimeError("No complete P4 feature rows were constructed.")
    panel = panel.sort_values("decision_date").reset_index(drop=True)
    metadata_out = {
        "source_common_intervals_n": len(common),
        "nested_residual_ready_intervals_n": sum(r["residual_ready"] for r in residual_rows),
        "feature_target_rows_n": len(panel),
        "h5_valid_n": int(np.isfinite(panel["target_h5"]).sum()),
        "h20_valid_n": int(np.isfinite(panel["target_h20"]).sum()),
        "exclusions": exclusions,
        "residual_specification": "Expanding OLS IMOEX_ret ~ const + Brent_ret + CNYRUB_ret; each interval residual uses strictly prior common intervals only.",
        "availability": "Residual and source returns become available only after the common source interval end; decision uses latest interval end strictly before decision date.",
    }
    return panel, metadata_out


def ols_predict(x_train: np.ndarray, y_train: np.ndarray, x_test: np.ndarray) -> np.ndarray:
    x_train = np.asarray(x_train, dtype=float)
    x_test = np.asarray(x_test, dtype=float)
    y_train = np.asarray(y_train, dtype=float)
    if x_train.ndim != 2 or x_test.ndim != 2 or x_train.shape[1] != x_test.shape[1]:
        raise ValueError("Invalid OLS design matrix dimensions.")
    design = np.column_stack([np.ones(len(x_train)), x_train])
    beta, *_ = np.linalg.lstsq(design, y_train, rcond=None)
    return np.column_stack([np.ones(len(x_test)), x_test]) @ beta


def walk_forward(panel: pd.DataFrame, decision_dates: list[str],
                 min_train: int = MIN_TRAIN) -> tuple[pd.DataFrame, pd.DataFrame]:
    predictions, folds = [], []
    for horizon in HORIZONS:
        target_col, end_col = f"target_h{horizon}", f"target_end_h{horizon}"
        z = panel.loc[np.isfinite(panel[target_col]) & panel[end_col].notna()].copy()
        z["fold_month"] = z["decision_date"].dt.to_period("M").astype(str)
        for month in sorted(z["fold_month"].unique()):
            test = z.loc[z["fold_month"].eq(month)].sort_values("decision_date")
            cutoff = test["decision_date"].min()
            train = z.loc[
                (z["decision_date"] < cutoff) & (z[end_col] < cutoff)
            ].copy()
            required = FEATURES_EXT
            tr = train.dropna(subset=required + [target_col])
            te = test.dropna(subset=required + [target_col])
            if len(tr) < min_train or te.empty:
                folds.append({
                    "horizon": horizon, "fold_month": month,
                    "status": "INSUFFICIENT_TRAIN" if len(tr) < min_train else "NO_TEST_ROWS",
                    "train_n": len(tr), "test_n": len(te),
                    "train_max_target_end": tr[end_col].max() if len(tr) else None,
                })
                continue
            y = tr[target_col].to_numpy(float)
            base_pred = ols_predict(tr[FEATURES_BASE].to_numpy(float), y,
                                    te[FEATURES_BASE].to_numpy(float))
            ext_pred = ols_predict(tr[FEATURES_EXT].to_numpy(float), y,
                                   te[FEATURES_EXT].to_numpy(float))
            for i, (_, row) in enumerate(te.iterrows()):
                predictions.append({
                    "horizon": horizon,
                    "decision_date": row["decision_date"],
                    "target_end_date": row[end_col],
                    "actual": float(row[target_col]),
                    "baseline_prediction": float(base_pred[i]),
                    "extended_prediction": float(ext_pred[i]),
                    "train_n": len(tr),
                    "fold_month": month,
                })
            folds.append({
                "horizon": horizon, "fold_month": month, "status": "FITTED",
                "train_n": len(tr), "test_n": len(te),
                "train_max_target_end": tr[end_col].max(),
            })
    pred = pd.DataFrame(predictions)
    if pred.empty:
        raise RuntimeError("No P4 OOS predictions; inspect Data Gate and local data.")
    return pred, pd.DataFrame(folds)


def circular_block_bootstrap(values: np.ndarray, repetitions: int = BOOTSTRAP_REPS,
                             block_days: int = BOOTSTRAP_BLOCK_DAYS,
                             seed: int = BOOTSTRAP_SEED) -> dict:
    x = np.asarray(values, dtype=float)
    valid = np.isfinite(x)
    observed = float(np.mean(x[valid])) if valid.any() else np.nan
    if len(x) < 2 * block_days or valid.sum() < 2:
        return {"n": int(valid.sum()), "mean_gain_mse": observed,
                "ci95_low": np.nan, "ci95_high": np.nan, "p_one_sided": np.nan}
    rng = np.random.default_rng(seed)
    n_blocks = int(np.ceil(len(x) / block_days))
    offsets = np.arange(block_days)
    boot = np.full(repetitions, np.nan)
    for first in range(0, repetitions, 128):
        count = min(128, repetitions - first)
        starts = rng.integers(0, len(x), size=(count, n_blocks))
        idx = ((starts[:, :, None] + offsets[None, None, :]) % len(x))
        idx = idx.reshape(count, -1)[:, :len(x)]
        sample = x[idx]
        n = np.isfinite(sample).sum(axis=1)
        boot[first:first + count] = np.divide(
            np.nansum(sample, axis=1), n,
            out=np.full(count, np.nan), where=n > 0,
        )
    boot = boot[np.isfinite(boot)]
    if not len(boot):
        return {"n": int(valid.sum()), "mean_gain_mse": observed,
                "ci95_low": np.nan, "ci95_high": np.nan, "p_one_sided": np.nan}
    centered = boot - observed
    p_value = (np.count_nonzero(centered >= observed) + 1) / (len(boot) + 1)
    lo, hi = np.quantile(boot, [0.025, 0.975])
    return {"n": int(valid.sum()), "mean_gain_mse": observed,
            "ci95_low": float(lo), "ci95_high": float(hi),
            "p_one_sided": float(p_value)}


def evaluate(pred: pd.DataFrame, decision_dates: list[str],
             repetitions: int = BOOTSTRAP_REPS) -> tuple[pd.DataFrame, ...]:
    metrics, inference, annual, five_year = [], [], [], []
    timeline = pd.DatetimeIndex(pd.to_datetime(decision_dates)).sort_values().unique()
    position = {d: i for i, d in enumerate(timeline)}
    for horizon, group in pred.groupby("horizon"):
        g = group.sort_values("decision_date").copy()
        y = g["actual"].to_numpy(float)
        loss_base = np.square(y - g["baseline_prediction"].to_numpy(float))
        loss_ext = np.square(y - g["extended_prediction"].to_numpy(float))
        mse_base, mse_ext = float(loss_base.mean()), float(loss_ext.mean())
        reduction = (mse_base - mse_ext) / mse_base if mse_base > 0 else np.nan
        metrics.append({
            "horizon": int(horizon), "oos_n": len(g),
            "baseline_mse": mse_base, "extended_mse": mse_ext,
            "relative_mse_reduction": reduction,
            "mde_1pct_met": bool(reduction >= MDE),
        })
        delta = np.full(len(timeline), np.nan)
        for date, gain in zip(g["decision_date"], loss_base - loss_ext):
            delta[position[pd.Timestamp(date)]] = gain
        inf = circular_block_bootstrap(
            delta, repetitions=repetitions, block_days=BOOTSTRAP_BLOCK_DAYS,
            seed=BOOTSTRAP_SEED + int(horizon),
        )
        inf.update({
            "horizon": int(horizon), "relative_mse_reduction": reduction,
            "test_role": "confirmatory" if horizon == 5 else "secondary",
        })
        inference.append(inf)
        g["year"] = g["decision_date"].dt.year
        for year, gy in g.groupby("year"):
            b = np.mean((gy["actual"] - gy["baseline_prediction"]) ** 2)
            e = np.mean((gy["actual"] - gy["extended_prediction"]) ** 2)
            annual.append({
                "horizon": int(horizon), "year": int(year), "oos_n": len(gy),
                "relative_mse_reduction": (b - e) / b if b > 0 else np.nan,
            })
        g["five_year_start"] = (g["year"] // 5) * 5
        for start, gy in g.groupby("five_year_start"):
            b = np.mean((gy["actual"] - gy["baseline_prediction"]) ** 2)
            e = np.mean((gy["actual"] - gy["extended_prediction"]) ** 2)
            five_year.append({
                "horizon": int(horizon),
                "period": f"{int(start)}-{int(start) + 4}", "oos_n": len(gy),
                "relative_mse_reduction": (b - e) / b if b > 0 else np.nan,
            })
    return (pd.DataFrame(metrics), pd.DataFrame(inference),
            pd.DataFrame(annual), pd.DataFrame(five_year))


def verdict(metrics: pd.DataFrame, inference: pd.DataFrame,
            folds: pd.DataFrame) -> str:
    primary = metrics.loc[metrics["horizon"].eq(5)]
    infer = inference.loc[inference["horizon"].eq(5)]
    if primary.empty or infer.empty:
        return "NO_VERDICT"
    m, i = primary.iloc[0], infer.iloc[0]
    if (not np.isfinite(m["relative_mse_reduction"])
            or not np.isfinite(i["p_one_sided"])
            or not np.isfinite(i["ci95_low"])
            or int(m["oos_n"]) < 2):
        return "NO_VERDICT"
    if m["relative_mse_reduction"] < MDE or i["p_one_sided"] >= 0.05:
        return "KILLED"
    fitted = folds.loc[(folds["horizon"].eq(5)) & (folds["status"].eq("FITTED"))]
    if fitted.empty:
        return "NO_VERDICT"
    return "STATISTICAL_PASS_PENDING_STABILITY_REVIEW"


def render_report(result: dict[str, Any]) -> str:
    m = result["metrics"]
    inf = result["inference"]
    primary = m.loc[m["horizon"].eq(5)].iloc[0]
    primary_inf = inf.loc[inf["horizon"].eq(5)].iloc[0]
    lines = [
        "# Stage 2 / Batch 4 — P4 OOS experiment results", "",
        f"**Empirical status: {result['verdict']}**", "",
        "Generated from the local user run. A code commit does not imply runtime verification.", "",
        "## Frozen specification", "",
        "- Source residual: expanding PIT OLS IMOEX_ret ~ const + Brent_ret + CNYRUB_ret; coefficients for interval t use only intervals strictly before t; minimum 756 prior common intervals.",
        "- Target: RGBI forward cumulative H5 primary; H20 secondary.",
        "- Baseline: RGBI trailing H1/H5/H20 + contemporaneous Brent and CNY/RUB returns.",
        "- Extended: identical baseline + the single lagged PIT IMOEX residual.",
        "- Monthly expanding walk-forward; minimum 756 training rows; full target-end purge; matched OOS dates.",
        "- H5 MDE: 1%; one confirmatory relation (Holm family size 1).",
        "- Paired circular moving-block bootstrap: 9,999 repetitions, 40 calendar-day blocks, seed 29.",
        "- No S&P 500, feature/lag/model search, portfolio metrics or Selector integration.", "",
        "## Primary H5", "",
        f"- OOS N: {int(primary['oos_n'])}",
        f"- Baseline MSE: {primary['baseline_mse']:.10g}",
        f"- Extended MSE: {primary['extended_mse']:.10g}",
        f"- Relative OOS MSE reduction: {primary['relative_mse_reduction']:.4%}",
        f"- MDE 1%: {'PASS' if primary['mde_1pct_met'] else 'FAIL'}",
        f"- Paired mean MSE gain: {primary_inf['mean_gain_mse']:.10g}",
        f"- 95% block-bootstrap CI: [{primary_inf['ci95_low']:.10g}, {primary_inf['ci95_high']:.10g}]",
        f"- One-sided p-value: {primary_inf['p_one_sided']:.6g}",
        "- Holm adjusted p-value: identical to raw p-value (family size 1).", "",
        "## Secondary H20", "",
        "H20 is descriptive/secondary and cannot rescue a failed H5 primary.", "",
    ]
    for row in m.loc[m["horizon"].eq(20)].itertuples():
        lines += [
            f"- OOS N: {row.oos_n}",
            f"- Relative OOS MSE reduction: {row.relative_mse_reduction:.4%}",
        ]
    lines += ["", "## Five-year H5 stability", "",
              "| Period | OOS N | Relative MSE reduction |", "|---|---:|---:|"]
    h5_stability = result["five_year"].loc[result["five_year"]["horizon"].eq(5)]
    for row in h5_stability.itertuples():
        lines.append(f"| {row.period} | {row.oos_n} | {row.relative_mse_reduction:.4%} |")
    lines += ["", "## Annual H5 diagnostics", "",
              "| Year | OOS N | Relative MSE reduction |", "|---:|---:|---:|"]
    for row in result["annual"].loc[result["annual"]["horizon"].eq(5)].itertuples():
        lines.append(f"| {row.year} | {row.oos_n} | {row.relative_mse_reduction:.4%} |")
    lines += ["", "## Monthly fold log", "",
              "| Horizon | Month | Status | Train N | Test N | Max train target end |",
              "|---:|---|---|---:|---:|---|"]
    for row in result["folds"].itertuples():
        lines.append(f"| H{row.horizon} | {row.fold_month} | {row.status} | {row.train_n} | {row.test_n} | {row.train_max_target_end or '—'} |")
    lines += ["", "## Interpretation", "",
              "- KILLED means the registered H5 specification failed the MDE or one-sided inference gate.",
              "- STATISTICAL_PASS_PENDING_STABILITY_REVIEW is not SURVIVED; review the pre-registered annual/five-year diagnostics.",
              "- NO_VERDICT means runtime/data/inference output was insufficient or invalid.",
              "- H20 cannot rescue H5. No causal claim or pure monetary-policy identification is made.",
              "- No portfolio metrics, sizing or Selector integration are included.", ""]
    return "\n".join(lines)


def run(processed_path: Path = DEFAULT_PROCESSED, panel_path: Path = DEFAULT_PANEL,
        gate_path: Path = DEFAULT_GATE, output_dir: Path = OUT,
        report_path: Path = REPORT, bootstrap_repetitions: int = BOOTSTRAP_REPS,
        min_train: int = MIN_TRAIN) -> dict:
    if min_train != MIN_TRAIN:
        raise ValueError(f"Frozen min_train is {MIN_TRAIN}; overrides are prohibited.")
    if bootstrap_repetitions != BOOTSTRAP_REPS:
        raise ValueError(f"Frozen bootstrap repetitions are {BOOTSTRAP_REPS}; overrides are prohibited.")
    pm, dm, series, decisions = load_inputs(processed_path, panel_path)
    gate = validate_gate(gate_path, pm, dm)
    panel, panel_meta = build_feature_target_panel(series, decisions, min_train=min_train)
    predictions, folds = walk_forward(panel, decisions, min_train=min_train)
    metrics, inference, annual, five_year = evaluate(
        predictions, decisions, repetitions=bootstrap_repetitions,
    )
    result = {
        "verdict": verdict(metrics, inference, folds),
        "metrics": metrics, "inference": inference, "annual": annual,
        "five_year": five_year, "folds": folds, "panel": panel,
        "predictions": predictions, "panel_metadata": panel_meta,
        "gate_status": gate["gate_status"],
        "processing_version": pm.get("processing_version"),
        "source_inventory_fingerprint": pm.get("source_inventory_fingerprint"),
        "decision_calendar_n": len(decisions),
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    panel.to_csv(output_dir / "feature_target_panel.csv", index=False)
    predictions.to_csv(output_dir / "oos_predictions.csv", index=False)
    folds.to_csv(output_dir / "fold_log.csv", index=False)
    metrics.to_csv(output_dir / "oos_metrics.csv", index=False)
    inference.to_csv(output_dir / "paired_inference.csv", index=False)
    annual.to_csv(output_dir / "annual_oos_metrics.csv", index=False)
    five_year.to_csv(output_dir / "five_year_stability.csv", index=False)
    metadata_out = {
        "verdict": result["verdict"], "gate_status": result["gate_status"],
        "processing_version": result["processing_version"],
        "source_inventory_fingerprint": result["source_inventory_fingerprint"],
        "decision_calendar_n": result["decision_calendar_n"],
        "panel_metadata": panel_meta,
        "frozen_parameters": {
            "min_train": MIN_TRAIN, "mde": MDE,
            "bootstrap_repetitions": BOOTSTRAP_REPS,
            "bootstrap_block_calendar_days": BOOTSTRAP_BLOCK_DAYS,
            "bootstrap_seed": BOOTSTRAP_SEED, "horizons": HORIZONS,
            "primary_horizon": 5, "secondary_horizon": 20,
            "features_baseline": FEATURES_BASE, "features_extended": FEATURES_EXT,
        },
    }
    (output_dir / "run_metadata.json").write_text(
        json.dumps(metadata_out, indent=2, default=str), encoding="utf-8",
    )
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(render_report(result), encoding="utf-8")
    print(f"P4 experiment complete: {result['verdict']}; report={report_path}")
    return result


def main():
    parser = argparse.ArgumentParser(description="Stage 2 Batch 4 / P4 frozen OOS experiment")
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_PROCESSED)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_PANEL)
    parser.add_argument("--gate-json", type=Path, default=DEFAULT_GATE)
    parser.add_argument("--output-dir", type=Path, default=OUT)
    parser.add_argument("--report", type=Path, default=REPORT)
    args = parser.parse_args()
    run(args.processed_db, args.decision_panel_db, args.gate_json,
        args.output_dir, args.report)


if __name__ == "__main__":
    main()
