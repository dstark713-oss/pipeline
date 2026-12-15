from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PROCESSED = ROOT / "data" / "gm_dataset" / "global_macro_processed.sqlite"
DEFAULT_PANEL = ROOT / "data" / "gm_dataset" / "global_macro_decision_panel.sqlite"
DEFAULT_OUT = ROOT / "data" / "gm_dataset" / "stage2_b1b"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage2_b1b_results.md"

PAIRS = (
    ("NASDAQ100_INDEX", "BTCUSDT_SPOT"),
    ("NASDAQ100_INDEX", "ETHUSDT_SPOT"),
    ("BTCUSDT_SPOT", "ETHUSDT_SPOT"),
)
HORIZONS = (1, 5, 20)
PRIMARY_HORIZON = 5
MIN_TRAIN = 756
MDE = 0.01
RV_WINDOW = 20
EPS = 1e-12
BOOTSTRAP_BLOCK = 40
BOOTSTRAP_REPS = 9999
BOOTSTRAP_SEED = 29
EXPECTED_PROCESSING_VERSION = "2026-12-14-mox-working-saturday-v5"


def _readonly(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"SQLite database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def _load_series(conn: sqlite3.Connection, instrument_id: str) -> dict:
    rows = conn.execute(
        """SELECT observation_date, close, status, continuity_segment
           FROM observations WHERE instrument_id=?
           ORDER BY observation_date, source_candle_time""",
        (instrument_id,),
    ).fetchall()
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
        valid = (segments[1:] == segments[:-1]) & (closes[1:] > 0) & (closes[:-1] > 0)
        idx = np.flatnonzero(valid) + 1
        returns[idx] = np.log(closes[idx] / closes[idx - 1])
    return {"dates": dates, "segments": segments, "returns": returns}


def _rv_window(series: dict, end_index: int, window: int = RV_WINDOW) -> float:
    start = end_index - window + 1
    if start < 1:
        return np.nan
    values = series["returns"][start:end_index + 1]
    if len(values) != window or not np.isfinite(values).all():
        return np.nan
    return float(np.dot(values, values))


def _future_rv(series: dict, decision: np.datetime64, horizon: int) -> tuple[float, str | None, str | None]:
    dates, returns, segments = series["dates"], series["returns"], series["segments"]
    prior = int(np.searchsorted(dates, decision, side="left") - 1)
    future = prior + 1
    end = future + horizon - 1
    if prior < 0 or end >= len(dates):
        return np.nan, None, None
    values = returns[future:end + 1]
    if (len(values) != horizon or not np.isfinite(values).all()
            or segments[prior] != segments[end]):
        return np.nan, str(dates[future]) if future < len(dates) else None, None
    return float(np.dot(values, values)), str(dates[future]), str(dates[end])


def _ols_predict(x_train: np.ndarray, y_train: np.ndarray, x_test: np.ndarray) -> np.ndarray:
    x_train = np.asarray(x_train, float)
    y_train = np.asarray(y_train, float)
    x_test = np.asarray(x_test, float)
    design = np.column_stack([np.ones(len(x_train)), x_train])
    beta, *_ = np.linalg.lstsq(design, y_train, rcond=None)
    return np.column_stack([np.ones(len(x_test)), x_test]) @ beta


def _block_indices(n: int, reps: int, block: int, rng: np.random.Generator) -> np.ndarray:
    n_blocks = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(reps, n_blocks))
    offsets = np.arange(block)
    return ((starts[:, :, None] + offsets[None, None, :]) % n).reshape(reps, -1)[:, :n]


def paired_block_bootstrap(values: np.ndarray, repetitions: int = BOOTSTRAP_REPS,
                           block: int = BOOTSTRAP_BLOCK, seed: int = BOOTSTRAP_SEED) -> dict:
    x = np.asarray(values, float)
    n_valid = int(np.isfinite(x).sum())
    observed = float(np.nanmean(x)) if n_valid else np.nan
    empty = {"n": n_valid, "timeline_n": len(x), "mean_gain_mse": observed,
             "ci95_low": np.nan, "ci95_high": np.nan, "p_one_sided": np.nan,
             "valid_reps": 0, "effective_n_median": np.nan}
    if len(x) < 2 * block or n_valid < 2 or not np.isfinite(observed):
        return empty
    rng = np.random.default_rng(seed)
    boot = np.full(repetitions, np.nan)
    effective = np.zeros(repetitions, dtype=int)
    for start in range(0, repetitions, 128):
        count = min(128, repetitions - start)
        idx = _block_indices(len(x), count, block, rng)
        sample = x[idx]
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
    return {"n": n_valid, "timeline_n": len(x), "mean_gain_mse": observed,
            "ci95_low": float(lo), "ci95_high": float(hi), "p_one_sided": float(p),
            "valid_reps": len(valid), "effective_n_median": float(np.median(effective))}


def _holm(values: list[float], family_size: int = 3) -> list[float]:
    p = np.asarray(values, float)
    out = np.full(len(p), np.nan)
    valid = np.flatnonzero(np.isfinite(p))
    order = valid[np.argsort(p[valid])]
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (family_size - rank) * p[idx])
        out[idx] = min(1.0, running)
    return out.tolist()


def build_feature_target_panel(processed_db: Path = DEFAULT_PROCESSED,
                               decision_panel_db: Path = DEFAULT_PANEL) -> tuple[pd.DataFrame, dict, list[str]]:
    """Build independent strict-prior RV20 features and future realized-variance labels."""
    instruments = sorted({x for pair in PAIRS for x in pair})
    with closing(_readonly(processed_db)) as conn:
        processed_meta = dict(conn.execute("SELECT key,value FROM metadata"))
        if processed_meta.get("processing_version") != EXPECTED_PROCESSING_VERSION:
            raise RuntimeError(f"Unexpected processing version: {processed_meta.get('processing_version')}")
        series = {iid: _load_series(conn, iid) for iid in instruments}
    with closing(_readonly(decision_panel_db)) as conn:
        panel_meta = dict(conn.execute("SELECT key,value FROM metadata"))
        expected = {
            "source_processing_version": processed_meta.get("processing_version"),
            "source_inventory_fingerprint": processed_meta.get("source_inventory_fingerprint"),
            "sample_upper_bound_inclusive": processed_meta.get("sample_upper_bound_inclusive"),
        }
        mismatches = {k: (panel_meta.get(k), v) for k, v in expected.items()
                      if v is not None and panel_meta.get(k) != v}
        if mismatches:
            raise RuntimeError(f"Processing lineage mismatch; B1-B blocked: {mismatches}")
        decision_dates = [r[0] for r in conn.execute(
            "SELECT decision_date FROM decision_points ORDER BY decision_date"
        )]
    records = []
    for source_id, recipient_id in PAIRS:
        source, recipient = series[source_id], series[recipient_id]
        for raw_day in decision_dates:
            day = np.datetime64(str(raw_day)[:10], "D")
            source_prior = int(np.searchsorted(source["dates"], day, side="left") - 1)
            recipient_prior = int(np.searchsorted(recipient["dates"], day, side="left") - 1)
            if source_prior < 0 or recipient_prior < 0:
                continue
            source_rv = _rv_window(source, source_prior)
            recipient_rv = _rv_window(recipient, recipient_prior)
            if not (np.isfinite(source_rv) and np.isfinite(recipient_rv)
                    and source_rv >= 0 and recipient_rv >= 0):
                continue
            row = {
                "decision_date": pd.Timestamp(day),
                "source_id": source_id,
                "recipient_id": recipient_id,
                "source_close_date": pd.Timestamp(source["dates"][source_prior]),
                "recipient_close_date": pd.Timestamp(recipient["dates"][recipient_prior]),
                "source_feature_age_days": int((day-source["dates"][source_prior]).astype("timedelta64[D]").astype(int)),
                "recipient_feature_age_days": int((day-recipient["dates"][recipient_prior]).astype("timedelta64[D]").astype(int)),
                "source_rv20": source_rv,
                "recipient_rv20": recipient_rv,
                "log_source_rv20": float(np.log(source_rv + EPS)),
                "log_recipient_rv20": float(np.log(recipient_rv + EPS)),
            }
            for horizon in HORIZONS:
                rv, start_date, end_date = _future_rv(recipient, day, horizon)
                row[f"future_rv_h{horizon}"] = rv
                row[f"target_h{horizon}"] = float(np.log(rv + EPS)) if np.isfinite(rv) else np.nan
                row[f"target_start_date_h{horizon}"] = start_date
                row[f"target_end_date_h{horizon}"] = end_date
            records.append(row)
    panel = pd.DataFrame(records)
    if panel.empty:
        raise RuntimeError("B1-B feature/target panel is empty")
    panel = panel.sort_values(["source_id", "recipient_id", "decision_date"]).reset_index(drop=True)
    metadata = {
        "processed_metadata": processed_meta,
        "decision_panel_metadata": panel_meta,
        "decision_timestamp_rule": panel_meta.get("decision_timestamp_rule"),
        "source_rv_feature": "sum of squared log returns over latest 20 valid source observations strictly before decision date",
        "recipient_baseline_feature": "sum of squared log returns over latest 20 valid recipient observations strictly before decision date",
        "future_target": "log(sum of squared recipient log returns over next H valid recipient observations + 1e-12)",
        "horizons": {"H1": "exploratory", "H5": "primary", "H20": "secondary"},
        "timing_limitation": "DATE_BASED_APPROXIMATION; daily closes do not establish exact cross-market intraday lead/lag.",
    }
    return panel, metadata, [str(x)[:10] for x in decision_dates]


def walk_forward(panel: pd.DataFrame, min_train: int = MIN_TRAIN) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, folds = [], []
    for source_id, recipient_id in PAIRS:
        pair = panel.loc[panel.source_id.eq(source_id) & panel.recipient_id.eq(recipient_id)].copy()
        for horizon in HORIZONS:
            target_col, end_col = f"target_h{horizon}", f"target_end_date_h{horizon}"
            z = pair.loc[np.isfinite(pair[target_col].to_numpy(float)) & pair[end_col].notna()].copy()
            z[end_col] = pd.to_datetime(z[end_col])
            z["fold_month"] = pd.to_datetime(z.decision_date).dt.to_period("M").astype(str)
            for month in sorted(z.fold_month.unique()):
                test = z.loc[z.fold_month.eq(month)].sort_values("decision_date")
                cutoff = pd.Timestamp(test.decision_date.min())
                train = z.loc[pd.to_datetime(z.decision_date).lt(cutoff) & z[end_col].lt(cutoff)].copy()
                if len(train) < min_train:
                    folds.append({"source_id": source_id, "recipient_id": recipient_id,
                                  "horizon": horizon, "fold_month": month,
                                  "status": "INSUFFICIENT_TRAIN", "train_n": len(train), "test_n": len(test)})
                    continue
                xb = train[["log_recipient_rv20"]].to_numpy(float)
                xe_b = test[["log_recipient_rv20"]].to_numpy(float)
                xx = train[["log_recipient_rv20", "log_source_rv20"]].to_numpy(float)
                xe_x = test[["log_recipient_rv20", "log_source_rv20"]].to_numpy(float)
                y = train[target_col].to_numpy(float)
                pb = _ols_predict(xb, y, xe_b)
                px = _ols_predict(xx, y, xe_x)
                for i, (_, r) in enumerate(test.iterrows()):
                    rows.append({
                        "source_id": source_id, "recipient_id": recipient_id, "horizon": horizon,
                        "decision_date": r.decision_date, "source_close_date": r.source_close_date,
                        "recipient_close_date": r.recipient_close_date,
                        "target_start_date": r[f"target_start_date_h{horizon}"],
                        "target_end_date": r[end_col], "actual": float(r[target_col]),
                        "baseline_prediction": float(pb[i]), "extended_prediction": float(px[i]),
                        "train_n": len(train), "fold_month": month,
                    })
                folds.append({"source_id": source_id, "recipient_id": recipient_id,
                              "horizon": horizon, "fold_month": month, "status": "FITTED",
                              "train_n": len(train), "test_n": len(test),
                              "first_test_date": str(test.decision_date.min()),
                              "last_test_date": str(test.decision_date.max()),
                              "train_max_target_end": str(train[end_col].max())})
    predictions = pd.DataFrame(rows)
    if predictions.empty:
        raise RuntimeError("B1-B produced no OOS predictions; check coverage and train minimum")
    return predictions.sort_values(["source_id", "recipient_id", "horizon", "decision_date"]).reset_index(drop=True), pd.DataFrame(folds)


def evaluate(predictions: pd.DataFrame, timeline_dates: list[str],
             repetitions: int = BOOTSTRAP_REPS) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    metrics, annual, inference = [], [], []
    timeline = pd.DatetimeIndex(pd.to_datetime(timeline_dates)).sort_values().unique()
    p = predictions.copy()
    p["year"] = pd.to_datetime(p.decision_date).dt.year
    for (source_id, recipient_id, horizon), g in p.groupby(["source_id", "recipient_id", "horizon"]):
        y = g.actual.to_numpy(float)
        pb, px = g.baseline_prediction.to_numpy(float), g.extended_prediction.to_numpy(float)
        lb, lx = np.square(y-pb), np.square(y-px)
        mb, mx = float(np.mean(lb)), float(np.mean(lx))
        gain = (mb-mx)/mb if mb > 0 else np.nan
        metrics.append({"source_id": source_id, "recipient_id": recipient_id, "horizon": int(horizon),
                        "n": len(g), "baseline_mse": mb, "extended_mse": mx,
                        "relative_mse_reduction": gain})
        for year, yg in g.groupby("year"):
            yy = yg.actual.to_numpy(float)
            bl = np.square(yy-yg.baseline_prediction.to_numpy(float))
            ex = np.square(yy-yg.extended_prediction.to_numpy(float))
            b, e = float(np.mean(bl)), float(np.mean(ex))
            annual.append({"source_id": source_id, "recipient_id": recipient_id, "horizon": int(horizon),
                           "year": int(year), "n": len(yg), "relative_mse_reduction": (b-e)/b if b > 0 else np.nan})
        positions = {d: i for i, d in enumerate(timeline)}
        delta = np.full(len(timeline), np.nan)
        for date_value, value in zip(pd.to_datetime(g.decision_date), lb-lx):
            delta[positions[date_value]] = value
        result = paired_block_bootstrap(delta, repetitions=repetitions,
                                        seed=BOOTSTRAP_SEED + PAIRS.index((source_id, recipient_id))*100 + int(horizon))
        result["relative_mse_reduction"] = gain
        inference.append({"source_id": source_id, "recipient_id": recipient_id, "horizon": int(horizon),
                          "test_family": "confirmatory" if int(horizon) == PRIMARY_HORIZON else
                                         ("exploratory" if int(horizon) == 1 else "secondary"),
                          **result})
    infer = pd.DataFrame(inference)
    mask = infer.horizon.eq(PRIMARY_HORIZON)
    infer["holm_p_family3"] = np.nan
    infer.loc[mask, "holm_p_family3"] = _holm(infer.loc[mask, "p_one_sided"].tolist(), family_size=3)
    return pd.DataFrame(metrics), pd.DataFrame(annual), infer


def write_report(path: Path, predictions: pd.DataFrame, folds: pd.DataFrame,
                 metrics: pd.DataFrame, annual: pd.DataFrame, inference: pd.DataFrame,
                 metadata: dict, repetitions: int) -> None:
    def f(x):
        return "NA" if pd.isna(x) else f"{x:.6g}"
    lines = [
        "# Stage 2 / Batch 1B — cross-market realized-volatility transmission", "",
        "Status: generated by the local user run; results require research review.", "",
        "## Frozen question", "",
        "Does trailing source-market realized volatility add OOS information about the recipient's future realized volatility beyond the recipient's own trailing realized volatility?", "",
        "This tests volatility information transmission, not broad risk transmission, causality, tail dependence or portfolio drawdown.", "",
        "## Frozen protocol", "",
        "- Directed pairs: NASDAQ100->BTC, NASDAQ100->ETH, BTC->ETH only.",
        "- Features: log trailing RV20 of recipient (baseline) and source (incremental feature); RV20 is the sum of squared log returns over the latest 20 valid observations strictly before decision date.",
        "- Target: log future recipient realized variance + 1e-12, over the next H valid recipient observations.",
        "- No EWMA, GARCH, classifier, alternative windows or model tournament.",
        "- H1 exploratory; H5 primary; H20 secondary. H1/H20 cannot rescue H5.",
        "- One OLS model; monthly expanding walk-forward; minimum 756 complete training rows; purge target intervals ending on/after test start; matched OOS dates.",
        f"- Primary MDE: >= {MDE:.1%} relative OOS MSE reduction.",
        f"- Primary inference: paired circular moving-block bootstrap ({repetitions} reps, block {BOOTSTRAP_BLOCK}, seed {BOOTSTRAP_SEED}); Holm FWER 5%, family size 3 across H5 relations.",
        "- Source and recipient use independent observed calendars; no row-shifting, forward-fill or synthetic zero returns.",
        "- Daily close dates do not certify intraday lead/lag synchronization.", "",
        "## Data lineage", "",
        f"- Processing version: {metadata['processed_metadata'].get('processing_version')}",
        f"- Source inventory fingerprint: {metadata['processed_metadata'].get('source_inventory_fingerprint')}",
        f"- Decision timestamp rule: {metadata.get('decision_timestamp_rule')}", "",
        "## OOS metrics", "",
        "| Source | Recipient | H | N | Baseline MSE | Extended MSE | Relative MSE reduction |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in metrics.sort_values(["source_id", "recipient_id", "horizon"]).itertuples():
        lines.append(f"| {r.source_id} | {r.recipient_id} | H{r.horizon} | {r.n} | {f(r.baseline_mse)} | {f(r.extended_mse)} | {f(r.relative_mse_reduction)} |")
    lines += ["", "## Paired inference", "",
              "| Source | Recipient | H | N | Mean MSE gain | 95% block CI | raw p | Holm p (H5 family=3) |",
              "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in inference.sort_values(["source_id", "recipient_id", "horizon"]).itertuples():
        ci = f"[{f(r.ci95_low)}, {f(r.ci95_high)}]" if r.horizon == PRIMARY_HORIZON else r.test_family
        lines.append(f"| {r.source_id} | {r.recipient_id} | H{r.horizon} | {r.n} | {f(r.mean_gain_mse)} | {ci} | {f(r.p_one_sided)} | {f(r.holm_p_family3)} |")
    lines += ["", "## Annual stability diagnostics", "",
              "Annual diagnostics are descriptive; no annual significance fishing.", "",
              "| Source | Recipient | H | Year | N | Relative MSE reduction |",
              "|---|---|---:|---:|---:|---:|"]
    for r in annual.sort_values(["source_id", "recipient_id", "horizon", "year"]).itertuples():
        lines.append(f"| {r.source_id} | {r.recipient_id} | H{r.horizon} | {r.year} | {r.n} | {f(r.relative_mse_reduction)} |")
    lines += ["", "## Fold diagnostics", "",
              f"- Fitted folds: {int(folds.status.eq('FITTED').sum())}; skipped folds: {int(folds.status.ne('FITTED').sum())}.",
              "", "## Verdict review", "",
              "SURVIVED requires Holm-adjusted p < 0.05, >=1% relative OOS MSE reduction and no material temporal instability. Annual diagnostics are provided for review; the frozen design did not define a numerical annual-stability cutoff, so no post-hoc automated cutoff is invented.",
              ""]
    for r in inference.loc[inference.horizon.eq(PRIMARY_HORIZON)].itertuples():
        passed = np.isfinite(r.holm_p_family3) and r.holm_p_family3 < 0.05 and r.relative_mse_reduction >= MDE
        gate = "STATISTICAL_AND_PRACTICAL_GATES_PASS" if passed else "KILLED"
        lines.append(f"- {r.source_id} -> {r.recipient_id}: **{gate}**; review annual diagnostics before assigning SURVIVED.")
    lines += ["", "## Output files", "", "- feature_target_panel.csv", "- oos_predictions.csv",
              "- oos_metrics.csv", "- annual_oos_metrics.csv", "- paired_inference.csv",
              "- fold_log.csv", "- run_metadata.json", ""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def _git_commit() -> str:
    import subprocess
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        return "UNKNOWN"


def run(processed_db: Path = DEFAULT_PROCESSED, decision_panel_db: Path = DEFAULT_PANEL,
        output_dir: Path = DEFAULT_OUT, report_path: Path = DEFAULT_REPORT,
        repetitions: int = BOOTSTRAP_REPS, min_train: int = MIN_TRAIN) -> dict:
    started = time.time()
    panel, metadata, timeline = build_feature_target_panel(processed_db, decision_panel_db)
    predictions, folds = walk_forward(panel, min_train=min_train)
    metrics, annual, inference = evaluate(predictions, timeline, repetitions=repetitions)
    output_dir.mkdir(parents=True, exist_ok=True)
    panel.to_csv(output_dir / "feature_target_panel.csv", index=False)
    predictions.to_csv(output_dir / "oos_predictions.csv", index=False)
    metrics.to_csv(output_dir / "oos_metrics.csv", index=False)
    annual.to_csv(output_dir / "annual_oos_metrics.csv", index=False)
    inference.to_csv(output_dir / "paired_inference.csv", index=False)
    folds.to_csv(output_dir / "fold_log.csv", index=False)
    metadata.update({
        "git_commit": _git_commit(), "run_timestamp_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "bootstrap_repetitions": repetitions, "bootstrap_block": BOOTSTRAP_BLOCK,
        "bootstrap_seed": BOOTSTRAP_SEED, "minimum_train_rows": min_train,
        "mde_relative_mse_reduction": MDE, "rv_window": RV_WINDOW,
        "python_version": sys.version, "numpy_version": np.__version__,
        "pandas_version": pd.__version__, "runtime_seconds": time.time()-started,
    })
    (output_dir / "run_metadata.json").write_text(json.dumps(metadata, indent=2, default=str), encoding="utf-8")
    write_report(report_path, predictions, folds, metrics, annual, inference, metadata, repetitions)
    return {"panel_rows": len(panel), "oos_rows": len(predictions), "metrics": metrics,
            "inference": inference, "output_dir": str(output_dir), "report": str(report_path)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 2 Batch 1B: cross-market realized-volatility transmission.")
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
