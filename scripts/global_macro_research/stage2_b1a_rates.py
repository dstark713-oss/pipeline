from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROCESSED = ROOT / "data" / "gm_dataset" / "global_macro_processed.sqlite"
DEFAULT_PANEL = ROOT / "data" / "gm_dataset" / "global_macro_decision_panel.sqlite"
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "stage2_b1a"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage2_b1a_results.md"

TARGETS = ("NASDAQ100_INDEX", "SP500_INDEX", "BTCUSDT_SPOT")
RATES = ("US13W", "US5Y", "US10Y")
HORIZONS = (5, 20)
PRIMARY_HORIZON = 5
MIN_TRAIN = 756
MDE = 0.01
BOOTSTRAP_BLOCK = 40
BOOTSTRAP_REPS = 9999
BOOTSTRAP_SEED = 29
RATE_MAX_AGE_DAYS = 1
EPS = 1e-12


def _readonly(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"SQLite database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def _ols_fit_predict(x_train: np.ndarray, y_train: np.ndarray, x_test: np.ndarray) -> np.ndarray:
    x_train = np.asarray(x_train, float)
    y_train = np.asarray(y_train, float)
    x_test = np.asarray(x_test, float)
    if x_train.ndim != 2 or x_test.ndim != 2 or x_train.shape[1] != x_test.shape[1]:
        raise ValueError("OLS feature matrices have incompatible shapes")
    design = np.column_stack([np.ones(len(x_train)), x_train])
    beta, *_ = np.linalg.lstsq(design, y_train, rcond=None)
    return np.column_stack([np.ones(len(x_test)), x_test]) @ beta


def _holm(p_values: list[float], family_size: int = 3) -> list[float]:
    p = np.asarray(p_values, float)
    out = np.full(len(p), np.nan)
    valid = np.flatnonzero(np.isfinite(p))
    order = valid[np.argsort(p[valid])]
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (family_size - rank) * p[idx])
        out[idx] = min(1.0, running)
    return out.tolist()


def _block_indices(n: int, reps: int, block: int, rng: np.random.Generator) -> np.ndarray:
    n_blocks = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(reps, n_blocks))
    offsets = np.arange(block)
    return ((starts[:, :, None] + offsets[None, None, :]) % n).reshape(reps, -1)[:, :n]


def paired_block_bootstrap(
    gain_timeline: np.ndarray,
    repetitions: int = BOOTSTRAP_REPS,
    block: int = BOOTSTRAP_BLOCK,
    seed: int = BOOTSTRAP_SEED,
) -> dict:
    """Circular MBB on full chronological decision timeline; NaN gaps stay in place."""
    values = np.asarray(gain_timeline, float)
    n_valid = int(np.isfinite(values).sum())
    observed = float(np.nanmean(values)) if n_valid else np.nan
    empty = {
        "n": n_valid, "timeline_n": int(len(values)), "mean_gain_mse": observed,
        "ci95_low": np.nan, "ci95_high": np.nan, "p_one_sided": np.nan,
        "valid_reps": 0, "effective_n_median": np.nan,
    }
    if len(values) < 2 * block or n_valid < 2 or not np.isfinite(observed):
        return empty
    rng = np.random.default_rng(seed)
    boot = np.full(repetitions, np.nan)
    effective = np.zeros(repetitions, dtype=int)
    for start in range(0, repetitions, 128):
        count = min(128, repetitions - start)
        idx = _block_indices(len(values), count, block, rng)
        sample = values[idx]
        counts = np.isfinite(sample).sum(axis=1)
        sums = np.nansum(sample, axis=1)
        boot[start:start + count] = np.divide(
            sums, counts, out=np.full(count, np.nan), where=counts > 0
        )
        effective[start:start + count] = counts
    valid = boot[np.isfinite(boot)]
    if not len(valid):
        return empty
    centered = valid - observed
    p = (np.count_nonzero(centered >= observed) + 1) / (len(valid) + 1)
    lo, hi = np.quantile(valid, [0.025, 0.975])
    return {
        "n": n_valid, "timeline_n": int(len(values)), "mean_gain_mse": observed,
        "ci95_low": float(lo), "ci95_high": float(hi), "p_one_sided": float(p),
        "valid_reps": int(len(valid)), "effective_n_median": float(np.median(effective)),
    }


def _load_series(conn: sqlite3.Connection, instrument_id: str) -> dict:
    rows = conn.execute(
        """SELECT observation_date, close, status, continuity_segment
           FROM observations WHERE instrument_id=?
           ORDER BY observation_date, source_candle_time""",
        (instrument_id,),
    ).fetchall()
    # Last source-candle row per date is canonical, including masked rows.
    by_date = {}
    for row in rows:
        by_date[str(row["observation_date"])[:10]] = dict(row)
    usable = [by_date[k] for k in sorted(by_date)
              if by_date[k]["status"] == "USABLE" and by_date[k]["close"] is not None]
    dates = np.asarray([r["observation_date"] for r in usable], dtype="datetime64[D]")
    closes = np.asarray([r["close"] for r in usable], dtype=float)
    segments = np.asarray([r["continuity_segment"] for r in usable], dtype=int)
    returns = np.full(len(usable), np.nan)
    if len(usable) > 1:
        ok = (segments[1:] == segments[:-1]) & (closes[1:] > 0) & (closes[:-1] > 0)
        idx = np.flatnonzero(ok) + 1
        returns[idx] = np.log(closes[idx] / closes[idx - 1])
    return {"dates": dates, "closes": closes, "segments": segments, "returns": returns}


def _trailing_sum(returns: np.ndarray, prior: int, window: int) -> float:
    start = prior - window + 1
    if start < 1:
        return np.nan
    x = returns[start:prior + 1]
    return float(np.sum(x)) if len(x) == window and np.isfinite(x).all() else np.nan


def _forward_target(series: dict, decision: np.datetime64, horizon: int) -> tuple[float, str | None]:
    dates, returns, segments = series["dates"], series["returns"], series["segments"]
    prior = int(np.searchsorted(dates, decision, side="left") - 1)
    future = prior + 1
    end = future + horizon - 1
    if prior < 0 or end >= len(dates):
        return np.nan, None
    x = returns[future:end + 1]
    if len(x) != horizon or not np.isfinite(x).all() or segments[prior] != segments[end]:
        return np.nan, None
    return float(np.sum(x)), str(dates[end])


def build_feature_target_panel(
    processed_db: Path = DEFAULT_PROCESSED,
    decision_panel_db: Path = DEFAULT_PANEL,
) -> tuple[pd.DataFrame, dict]:
    """Strict-prior own-return features, fresh rate changes and future log-return labels."""
    with _readonly(processed_db) as conn:
        processed_meta = dict(conn.execute("SELECT key,value FROM metadata"))
        if processed_meta.get("processing_version") != "2026-12-14-mox-working-saturday-v5":
            raise RuntimeError(f"Unexpected processing version: {processed_meta.get('processing_version')}")
        series = {iid: _load_series(conn, iid) for iid in (*TARGETS, *RATES)}
    with _readonly(decision_panel_db) as conn:
        panel_meta = dict(conn.execute("SELECT key,value FROM metadata"))
        expected = {
            "source_processing_version": processed_meta.get("processing_version"),
            "source_inventory_fingerprint": processed_meta.get("source_inventory_fingerprint"),
            "sample_upper_bound_inclusive": processed_meta.get("sample_upper_bound_inclusive"),
        }
        mismatches = {k: (panel_meta.get(k), v) for k, v in expected.items()
                      if v is not None and panel_meta.get(k) != v}
        if mismatches:
            raise RuntimeError(f"Processing lineage mismatch; B1-A blocked: {mismatches}")
        decision_dates = [r[0] for r in conn.execute(
            "SELECT decision_date FROM decision_points ORDER BY decision_date"
        )]
        rate_rows = conn.execute(
            """SELECT decision_date,instrument_id,feature_status,pit_eligibility,
                      source_observation_date,feature_age_days,feature_yield_change_bps
               FROM features WHERE instrument_id IN (?,?,?)
               ORDER BY decision_date,instrument_id""", RATES
        ).fetchall()
    rate_map = {(str(r["decision_date"])[:10], r["instrument_id"]): dict(r) for r in rate_rows}
    records = []
    for raw_day in decision_dates:
        day = str(raw_day)[:10]
        d = np.datetime64(day, "D")
        rate_values = []
        rate_ok = True
        rate_dates = []
        for rate in RATES:
            row = rate_map.get((day, rate))
            valid = (
                row is not None
                and row["pit_eligibility"] == "DATE_BASED_APPROXIMATION"
                and row["feature_age_days"] is not None
                and int(row["feature_age_days"]) <= RATE_MAX_AGE_DAYS
                and row["feature_yield_change_bps"] is not None
                and np.isfinite(float(row["feature_yield_change_bps"]))
            )
            if not valid:
                rate_ok = False
                break
            rate_values.append(float(row["feature_yield_change_bps"]))
            rate_dates.append(str(row["source_observation_date"])[:10])
        if not rate_ok:
            continue
        for target in TARGETS:
            s = series[target]
            prior = int(np.searchsorted(s["dates"], d, side="left") - 1)
            if prior < 0:
                continue
            own = [_trailing_sum(s["returns"], prior, w) for w in (1, 5, 20)]
            if not np.isfinite(own).all():
                continue
            # Keep each decision origin; target construction is strict post-D.
            row = {
                "decision_date": pd.Timestamp(d),
                "instrument_id": target,
                "source_close_date": pd.Timestamp(s["dates"][prior]),
                "feature_age_days_target": int((d - s["dates"][prior]).astype("timedelta64[D]").astype(int)),
                "own_return_1": own[0], "own_return_5": own[1], "own_return_20": own[2],
                "us13w_change_bps": rate_values[0], "us5y_change_bps": rate_values[1],
                "us10y_change_bps": rate_values[2],
                "us13w_source_date": rate_dates[0], "us5y_source_date": rate_dates[1],
                "us10y_source_date": rate_dates[2],
            }
            for h in HORIZONS:
                actual, end_date = _forward_target(s, d, h)
                row[f"target_h{h}"] = actual
                row[f"target_end_date_h{h}"] = end_date
            records.append(row)
    panel = pd.DataFrame(records)
    if panel.empty:
        raise RuntimeError("B1-A feature/target panel is empty after strict eligibility")
    panel = panel.sort_values(["instrument_id", "decision_date"]).reset_index(drop=True)
    metadata = {
        "processed_metadata": processed_meta,
        "decision_panel_metadata": panel_meta,
        "decision_timestamp_rule": panel_meta.get("decision_timestamp_rule"),
        "rate_age_cap_days": RATE_MAX_AGE_DAYS,
        "rate_ids": list(RATES),
        "target_ids": list(TARGETS),
        "feature_definition": "Trailing cumulative log returns over 1/5/20 valid target observations, ending strictly before decision date; all three rate changes <=1 calendar day old.",
        "target_definition": "Sum of next H valid close-to-close log returns after decision date; continuity breaks invalidate target.",
        "timing_limitation": "DATE_BASED_APPROXIMATION; daily closes do not certify publication-time PIT or intraday synchronization.",
    }
    return panel, metadata


def walk_forward(panel: pd.DataFrame, min_train: int = MIN_TRAIN) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, folds = [], []
    for target in TARGETS:
        target_panel = panel.loc[panel.instrument_id.eq(target)].copy()
        for horizon in HORIZONS:
            target_col, end_col = f"target_h{horizon}", f"target_end_date_h{horizon}"
            z = target_panel.loc[
                np.isfinite(target_panel[target_col].to_numpy(float))
                & target_panel[end_col].notna()
            ].copy()
            z[end_col] = pd.to_datetime(z[end_col])
            z["fold_month"] = pd.to_datetime(z.decision_date).dt.to_period("M").astype(str)
            for month in sorted(z.fold_month.unique()):
                test = z.loc[z.fold_month.eq(month)].sort_values("decision_date")
                cutoff = pd.Timestamp(test.decision_date.min())
                train = z.loc[
                    pd.to_datetime(z.decision_date).lt(cutoff)
                    & z[end_col].lt(cutoff)
                ].copy()
                if len(train) < min_train:
                    folds.append({"instrument_id": target, "horizon": horizon,
                                  "fold_month": month, "status": "INSUFFICIENT_TRAIN",
                                  "train_n": len(train), "test_n": len(test)})
                    continue
                own_cols = ["own_return_1", "own_return_5", "own_return_20"]
                rate_cols = ["us13w_change_bps", "us5y_change_bps", "us10y_change_bps"]
                xb = train[own_cols].to_numpy(float)
                xe_b = test[own_cols].to_numpy(float)
                xx = train[own_cols + rate_cols].to_numpy(float)
                xe_x = test[own_cols + rate_cols].to_numpy(float)
                y = train[target_col].to_numpy(float)
                pred_b = _ols_fit_predict(xb, y, xe_b)
                pred_x = _ols_fit_predict(xx, y, xe_x)
                for i, (_, r) in enumerate(test.iterrows()):
                    rows.append({
                        "instrument_id": target, "horizon": horizon,
                        "decision_date": r.decision_date, "source_close_date": r.source_close_date,
                        "target_end_date": r[end_col], "actual": float(r[target_col]),
                        "baseline_prediction": float(pred_b[i]),
                        "extended_prediction": float(pred_x[i]),
                        "train_n": int(len(train)), "fold_month": month,
                    })
                folds.append({"instrument_id": target, "horizon": horizon,
                              "fold_month": month, "status": "FITTED",
                              "train_n": len(train), "test_n": len(test),
                              "first_test_date": str(test.decision_date.min()),
                              "last_test_date": str(test.decision_date.max()),
                              "train_max_target_end": str(train[end_col].max())})
    predictions = pd.DataFrame(rows)
    if predictions.empty:
        raise RuntimeError("B1-A produced no OOS predictions; check coverage and train minimum")
    return predictions.sort_values(["instrument_id", "horizon", "decision_date"]).reset_index(drop=True), pd.DataFrame(folds)


def evaluate(
    predictions: pd.DataFrame,
    timeline_dates: list[str],
    repetitions: int = BOOTSTRAP_REPS,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    metrics, annual, inference = [], [], []
    timeline = pd.DatetimeIndex(pd.to_datetime(timeline_dates)).sort_values().unique()
    p = predictions.copy()
    p["year"] = pd.to_datetime(p.decision_date).dt.year
    for (target, horizon), g in p.groupby(["instrument_id", "horizon"]):
        y = g.actual.to_numpy(float)
        pb = g.baseline_prediction.to_numpy(float)
        px = g.extended_prediction.to_numpy(float)
        lb, lx = np.square(y - pb), np.square(y - px)
        mse_b, mse_x = float(np.mean(lb)), float(np.mean(lx))
        gain = (mse_b - mse_x) / mse_b if mse_b > 0 else np.nan
        metrics.append({"instrument_id": target, "horizon": int(horizon), "n": len(g),
                        "baseline_mse": mse_b, "extended_mse": mse_x,
                        "relative_mse_reduction": gain})
        for year, yg in g.groupby("year"):
            ay = yg.actual.to_numpy(float)
            bl = np.square(ay - yg.baseline_prediction.to_numpy(float))
            ex = np.square(ay - yg.extended_prediction.to_numpy(float))
            bm, em = float(np.mean(bl)), float(np.mean(ex))
            annual.append({"instrument_id": target, "horizon": int(horizon), "year": int(year),
                           "n": len(yg), "baseline_mse": bm, "extended_mse": em,
                           "relative_mse_reduction": (bm-em)/bm if bm > 0 else np.nan})
        # Preserve every canonical decision date in the bootstrap timeline.
        gain_by_date = pd.Series(mse_b if False else np.nan, index=timeline, dtype=float)
        row_gain = pd.Series(lb - lx, index=pd.to_datetime(g.decision_date)).groupby(level=0).mean()
        gain_by_date.loc[g.decision_date.to_numpy()] = row_gain.reindex(pd.to_datetime(g.decision_date)).to_numpy()
        # Multiple target rows can share a date, but per-target inference has one row/date.
        delta_timeline = np.full(len(timeline), np.nan)
        positions = {d: i for i, d in enumerate(timeline)}
        for date_value, delta in zip(pd.to_datetime(g.decision_date), lb - lx):
            delta_timeline[positions[date_value]] = delta
        result = paired_block_bootstrap(delta_timeline, repetitions=repetitions,
                                        seed=BOOTSTRAP_SEED + TARGETS.index(target) * 100 + int(horizon))
        result["relative_mse_reduction"] = gain
        result["holm_p_family3"] = np.nan
        inference.append({"instrument_id": target, "horizon": int(horizon),
                          "test_family": "confirmatory" if int(horizon) == PRIMARY_HORIZON else "secondary",
                          **result})
    infer = pd.DataFrame(inference)
    mask = infer.horizon.eq(PRIMARY_HORIZON)
    infer.loc[mask, "holm_p_family3"] = _holm(infer.loc[mask, "p_one_sided"].tolist(), family_size=3)
    # Merge adjusted p values back into all rows; H20 remains descriptive.
    return pd.DataFrame(metrics), pd.DataFrame(annual), infer


def write_report(path: Path, predictions: pd.DataFrame, folds: pd.DataFrame,
                 metrics: pd.DataFrame, annual: pd.DataFrame, inference: pd.DataFrame,
                 metadata: dict, repetitions: int) -> None:
    def f(x):
        return "NA" if pd.isna(x) else f"{x:.6g}"
    lines = [
        "# Stage 2 / Batch 1A — US rates to forward returns", "",
        "Status: generated by the local user run; results require research review.", "",
        "## Frozen question", "",
        "Do US13W/US5Y/US10Y nominal yield changes add OOS information about H5/H20 forward returns beyond target own-history returns?", "",
        "This is conditional prediction, not causal identification or a standalone trading signal.", "",
        "## Frozen protocol", "",
        "- Targets: NASDAQ100_INDEX, SP500_INDEX, BTCUSDT_SPOT; all three US yield markers jointly.",
        "- Rate freshness: source age <=1 calendar day at 00:05 UTC; DATE_BASED_APPROXIMATION, not certified publication-time PIT.",
        "- Baseline: OLS with own trailing cumulative log returns over 1/5/20 valid observations.",
        "- Extended: same baseline plus US13W/US5Y/US10Y yield changes in bps.",
        "- H5 primary; H20 secondary. One OLS model; monthly expanding walk-forward; minimum 756 complete training rows.",
        "- Training labels must end strictly before the first test decision date. Baseline/extended predictions use identical dates.",
        f"- Primary MDE: >= {MDE:.1%} relative OOS MSE reduction.",
        f"- Primary inference: paired circular moving-block bootstrap ({repetitions} reps, block {BOOTSTRAP_BLOCK}, seed {BOOTSTRAP_SEED}); Holm FWER 5%, family size 3 across H5 targets.",
        "- H20 is secondary and cannot rescue a failed H5 primary result.",
        "- No portfolio metrics or sizing.", "",
        "## Data lineage and limitations", "",
        f"- Processing version: {metadata['processed_metadata'].get('processing_version')}",
        f"- Source inventory fingerprint: {metadata['processed_metadata'].get('source_inventory_fingerprint')}",
        f"- Decision timestamp rule: {metadata.get('decision_timestamp_rule')}",
        "- Yield observations use the approved date-based approximation; actual vendor publication timestamps are not certified.",
        "- Daily close-to-close targets do not establish intraday lead/lag.", "",
        "## OOS metrics", "",
        "| Instrument | H | N | Baseline MSE | Extended MSE | Relative MSE reduction |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in metrics.sort_values(["instrument_id", "horizon"]).itertuples():
        lines.append(f"| {r.instrument_id} | H{r.horizon} | {r.n} | {f(r.baseline_mse)} | {f(r.extended_mse)} | {f(r.relative_mse_reduction)} |")
    lines += ["", "## Paired inference", "",
              "| Instrument | H | N | Mean MSE gain | 95% block CI | raw p | Holm p (H5 family=3) | MDE met |",
              "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in inference.sort_values(["instrument_id", "horizon"]).itertuples():
        ci = f"[{f(r.ci95_low)}, {f(r.ci95_high)}]" if r.horizon == PRIMARY_HORIZON else "secondary"
        lines.append(f"| {r.instrument_id} | H{r.horizon} | {r.n} | {f(r.mean_gain_mse)} | {ci} | {f(r.p_one_sided)} | {f(r.holm_p_family3)} | {'YES' if r.relative_mse_reduction >= MDE else 'NO'} |")
    lines += ["", "## Annual stability diagnostics", "",
              "Annual results are descriptive. No post-hoc annual significance tests are performed.", "",
              "| Instrument | H | Year | N | Relative MSE reduction |",
              "|---|---:|---:|---:|---:|"]
    for r in annual.sort_values(["instrument_id", "horizon", "year"]).itertuples():
        lines.append(f"| {r.instrument_id} | H{r.horizon} | {r.year} | {r.n} | {f(r.relative_mse_reduction)} |")
    lines += ["", "## Walk-forward fold log", "",
              f"- Fitted folds: {int(folds.status.eq('FITTED').sum())}; skipped folds: {int(folds.status.ne('FITTED').sum())}.",
              "- Every fitted fold uses an expanding history; training target endpoints are strictly before the test month.",
              "", "## Verdicts", "",
              "Binary verdicts apply only to H5. SURVIVED requires Holm-adjusted p < 0.05, relative MSE reduction >=1%, and no material temporal instability. Annual diagnostics are provided for independent review; this implementation does not automatically infer temporal stability from annual sign counts.",
              ""]
    for r in inference.loc[inference.horizon.eq(PRIMARY_HORIZON)].itertuples():
        passed = (np.isfinite(r.holm_p_family3) and r.holm_p_family3 < 0.05
                  and np.isfinite(r.relative_mse_reduction) and r.relative_mse_reduction >= MDE)
        verdict = "SURVIVED" if passed else "KILLED"
        lines.append(f"- {r.instrument_id}: **{verdict}** on statistical + practical criteria; temporal stability requires review of annual diagnostics.")
    lines += ["", "## Output files", "",
              "- feature_target_panel.csv", "- oos_predictions.csv", "- oos_metrics.csv",
              "- annual_oos_metrics.csv", "- paired_inference.csv", "- fold_log.csv",
              "- run_metadata.json", ""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def run(processed_db: Path = DEFAULT_PROCESSED, decision_panel_db: Path = DEFAULT_PANEL,
        output_dir: Path = DEFAULT_OUT, report_path: Path = DEFAULT_REPORT,
        repetitions: int = BOOTSTRAP_REPS, min_train: int = MIN_TRAIN) -> dict:
    started = time.time()
    panel, metadata = build_feature_target_panel(processed_db, decision_panel_db)
    predictions, folds = walk_forward(panel, min_train=min_train)
    timeline = panel.decision_date.drop_duplicates().sort_values().dt.strftime("%Y-%m-%d").tolist()
    metrics, annual, inference = evaluate(predictions, timeline, repetitions=repetitions)
    output_dir.mkdir(parents=True, exist_ok=True)
    panel.to_csv(output_dir / "feature_target_panel.csv", index=False)
    predictions.to_csv(output_dir / "oos_predictions.csv", index=False)
    metrics.to_csv(output_dir / "oos_metrics.csv", index=False)
    annual.to_csv(output_dir / "annual_oos_metrics.csv", index=False)
    inference.to_csv(output_dir / "paired_inference.csv", index=False)
    folds.to_csv(output_dir / "fold_log.csv", index=False)
    metadata.update({
        "git_commit": _git_commit(),
        "run_timestamp_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "bootstrap_repetitions": repetitions, "bootstrap_block": BOOTSTRAP_BLOCK,
        "bootstrap_seed": BOOTSTRAP_SEED, "minimum_train_rows": min_train,
        "mde_relative_mse_reduction": MDE,
        "python_version": sys.version, "numpy_version": np.__version__,
        "pandas_version": pd.__version__, "runtime_seconds": time.time() - started,
    })
    (output_dir / "run_metadata.json").write_text(json.dumps(metadata, indent=2, default=str), encoding="utf-8")
    write_report(report_path, predictions, folds, metrics, annual, inference, metadata, repetitions)
    return {"panel_rows": len(panel), "oos_rows": len(predictions), "metrics": metrics,
            "inference": inference, "output_dir": str(output_dir), "report": str(report_path)}


def _git_commit() -> str:
    import subprocess
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        return "UNKNOWN"


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 2 Batch 1A: US rates -> forward returns.")
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_PROCESSED)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_PANEL)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--bootstrap-repetitions", type=int, default=BOOTSTRAP_REPS)
    parser.add_argument("--min-train", type=int, default=MIN_TRAIN)
    args = parser.parse_args()
    if args.bootstrap_repetitions < 100:
        raise ValueError("Use >=100 bootstrap repetitions even for a smoke run.")
    result = run(args.processed_db, args.decision_panel_db, args.output_dir, args.report,
                 args.bootstrap_repetitions, args.min_train)
    print(json.dumps({k: (v.to_dict("records") if isinstance(v, pd.DataFrame) else v)
                      for k, v in result.items()}, indent=2, default=str))


if __name__ == "__main__":
    main()
