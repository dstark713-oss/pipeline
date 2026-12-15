from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data/gm_dataset/global_macro_processed.sqlite"
PANEL = ROOT / "data/gm_dataset/global_macro_decision_panel.sqlite"
MIN_TRAIN = 756
HORIZONS = (5, 20)
MDE = 0.01
BOOTSTRAP_REPS = 9999
BOOTSTRAP_BLOCK = 40
BOOTSTRAP_SEED = 29
MAX_AGE_DAYS = 3
EXPECTED_VERSION = "2026-12-14-mox-working-saturday-v5"


def readonly(path: Path):
    if not path.exists():
        raise FileNotFoundError(f"SQLite database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def metadata(conn):
    return {r["key"]: r["value"] for r in conn.execute("SELECT key,value FROM metadata")}


def load_series(conn, instrument_id):
    rows = conn.execute(
        """SELECT observation_date, close, status, continuity_segment, source_candle_time
           FROM observations WHERE instrument_id=?
           ORDER BY observation_date, source_candle_time""", (instrument_id,)
    ).fetchall()
    by_day = {}
    for row in rows:
        by_day[str(row["observation_date"])[:10]] = dict(row)
    usable = [by_day[k] for k in sorted(by_day)
              if by_day[k]["status"] == "USABLE" and by_day[k]["close"] is not None
              and float(by_day[k]["close"]) > 0]
    dates = pd.to_datetime([x["observation_date"] for x in usable])
    closes = np.asarray([float(x["close"]) for x in usable], float)
    segments = np.asarray([int(x["continuity_segment"]) for x in usable], int)
    ret = np.full(len(usable), np.nan)
    if len(usable) > 1:
        ok = (segments[1:] == segments[:-1]) & (closes[1:] > 0) & (closes[:-1] > 0)
        idx = np.flatnonzero(ok) + 1
        ret[idx] = np.log(closes[idx] / closes[idx - 1])
    return {"dates": dates, "close": closes, "segments": segments, "returns": ret,
            "rows": usable}


def common_returns(a, b):
    da = {d: i for i, d in enumerate(a["dates"])}
    db = {d: i for i, d in enumerate(b["dates"])}
    dates = sorted(set(da).intersection(db))
    out = []
    prev_a = prev_b = None
    prev_date = None
    for d in dates:
        ia, ib = da[d], db[d]
        valid = False
        ra = rb = np.nan
        if prev_a is not None and prev_b is not None:
            valid = (a["segments"][ia] == a["segments"][prev_a]
                     and b["segments"][ib] == b["segments"][prev_b]
                     and a["close"][ia] > 0 and a["close"][prev_a] > 0
                     and b["close"][ib] > 0 and b["close"][prev_b] > 0)
            if valid:
                ra = float(np.log(a["close"][ia] / a["close"][prev_a]))
                rb = float(np.log(b["close"][ib] / b["close"][prev_b]))
        interval_start = prev_date.strftime("%Y-%m-%d") if prev_date is not None else None
        interval_days = int((d - prev_date).days) if prev_date is not None else np.nan
        out.append((d, ra, rb, interval_start, interval_days))
        prev_a, prev_b = ia, ib
        prev_date = d
    return pd.DataFrame(out, columns=["date", "return_a", "return_b", "interval_start_date", "interval_days"])


def own_trailing(series, decision, window):
    prior = int(series["dates"].searchsorted(pd.Timestamp(decision), side="left") - 1)
    if prior < window:
        return np.nan
    x = series["returns"][prior-window+1:prior+1]
    return float(np.sum(x)) if len(x) == window and np.isfinite(x).all() else np.nan


def forward_target(series, decision, horizon):
    """Sum exactly the next H observed close-to-close returns after decision."""
    if not isinstance(horizon, (int, np.integer)) or horizon < 1:
        raise ValueError("horizon must be a positive integer")

    decision_ts = pd.Timestamp(decision)
    # First observation strictly AFTER the decision timestamp. If a close
    # exists on the decision date, its return is known at decision time and
    # must not enter the forward target.
    start = int(series["dates"].searchsorted(decision_ts, side="right"))
    prior, end = start - 1, start + horizon - 1
    if prior < 0 or end >= len(series["dates"]):
        return np.nan, None

    x = series["returns"][start:end + 1]
    if len(x) != horizon or not np.isfinite(x).all():
        return np.nan, None

    # Reject any continuity-segment transition anywhere across the
    # close-to-close interval, not merely a coincidental endpoint match.
    segments = series["segments"][prior:end + 1]
    if len(segments) != horizon + 1 or not np.all(segments == segments[0]):
        return np.nan, None

    return float(np.sum(x)), series["dates"][end].strftime("%Y-%m-%d")


def source_at(common, decision, col):
    prior = common.loc[common.date < pd.Timestamp(decision)]
    if prior.empty:
        return np.nan, np.nan, None
    row = prior.iloc[-1]
    age = (pd.Timestamp(decision) - row.date).days
    value = float(row[col]) if pd.notna(row[col]) else np.nan
    if age > MAX_AGE_DAYS:
        value = np.nan
    return value, age, row.date.strftime("%Y-%m-%d")


def build_panel(processed_path, panel_path, mode, target_id):
    with closing(readonly(processed_path)) as c:
        pm = metadata(c)
        ids = ["BRENT_FUT_YAHOO", "COPPER_FUT_YAHOO"] if mode == "p21" else ["BRENT_FUT_YAHOO", "CNYRUB_TOM"]
        series = {iid: load_series(c, iid) for iid in ids + [target_id]}
    with closing(readonly(panel_path)) as c:
        dm = metadata(c)
        decision_dates = [r[0] for r in c.execute("SELECT decision_date FROM decision_points ORDER BY decision_date")]
    if pm.get("processing_version") != EXPECTED_VERSION:
        raise ValueError(f"Unexpected processing_version: {pm.get('processing_version')}")
    for key in ("sample_upper_bound_inclusive", "source_inventory_fingerprint"):
        if pm.get(key) != dm.get(key if key == "sample_upper_bound_inclusive" else "source_inventory_fingerprint"):
            raise ValueError(f"Processed/panel lineage mismatch: {key}")
    if dm.get("source_processing_version") != pm.get("processing_version"):
        raise ValueError("Processed/panel processing_version mismatch")

    common = common_returns(series[ids[0]], series[ids[1]])
    common = common.dropna(subset=["return_a", "return_b"]).reset_index(drop=True)
    rows = []
    for decision in decision_dates:
        decision_ts = pd.Timestamp(decision)
        ra, age_a, source_date = source_at(common, decision, "return_a")
        rb, age_b, _ = source_at(common, decision, "return_b")
        own = [own_trailing(series[target_id], decision, h) for h in (1, 5, 20)]
        target_prior = int(series[target_id]["dates"].searchsorted(decision_ts, side="left") - 1)
        target_source_date = series[target_id]["dates"][target_prior].strftime("%Y-%m-%d") if target_prior >= 0 else None
        target_age = (decision_ts - pd.Timestamp(target_source_date)).days if target_source_date else np.nan
        target_values = {h: forward_target(series[target_id], decision, h) for h in HORIZONS}
        source_row = common.loc[common.date.eq(pd.Timestamp(source_date))].iloc[-1] if source_date is not None else None
        base = {"decision_date": decision, "source_date": source_date,
                "source_age_days": max(age_a, age_b) if np.isfinite(age_a) and np.isfinite(age_b) else np.nan,
                "target_source_date": target_source_date, "target_feature_age_days": target_age,
                "source_interval_start_date": source_row.interval_start_date if source_row is not None else None,
                "source_interval_days": source_row.interval_days if source_row is not None else np.nan,
                "source_a_return": ra, "source_b_return": rb,
                "own_return_1": own[0], "own_return_5": own[1], "own_return_20": own[2]}
        if mode == "p21":
            threshold_end = pd.Timestamp(source_date) if source_date is not None else decision_ts
            prior = common.loc[common.date < threshold_end].tail(252)
            if len(prior) >= 126:
                q90 = float(prior.return_a.abs().quantile(.90))
                q50 = float(prior.return_b.abs().quantile(.50))
                strong = np.isfinite(ra) and abs(ra) > q90
                confirm = strong and np.sign(ra) == np.sign(rb) and abs(rb) > q50
                base["strong_brent_signed"] = float(np.sign(ra)) if strong else 0.0
                base["copper_confirmation_signed"] = float(np.sign(ra)) if confirm else 0.0
                base["oil_state"] = ("strong_up_" if ra > 0 else "strong_down_") + ("confirmed" if confirm else "unconfirmed") if strong else "neutral"
            else:
                base.update({"strong_brent_signed": np.nan, "copper_confirmation_signed": np.nan, "oil_state": "insufficient_history"})
        else:
            base["interaction_raw"] = ra * rb if np.isfinite(ra) and np.isfinite(rb) else np.nan
        for h, (value, end_date) in target_values.items():
            base[f"target_h{h}"] = value
            base[f"target_end_h{h}"] = end_date
        rows.append(base)
    panel = pd.DataFrame(rows)
    panel = panel.loc[panel.source_age_days.le(MAX_AGE_DAYS) & panel.target_feature_age_days.le(MAX_AGE_DAYS)].copy()
    meta = {"processing_version": pm.get("processing_version"),
            "source_inventory_fingerprint": pm.get("source_inventory_fingerprint"),
            "decision_timestamp_rule": dm.get("decision_timestamp_rule"),
            "mode": mode, "target_id": target_id,
            "common_calendar_n": int(len(common)), "max_source_age_days": MAX_AGE_DAYS, "max_target_own_feature_age_days": MAX_AGE_DAYS,
            "feature_calendar": "Common observed source dates; strictly prior to decision date."}
    return panel, meta, decision_dates


def ols_predict(x_train, y_train, x_test):
    x_train = np.asarray(x_train, float)
    x_test = np.asarray(x_test, float)
    design = np.column_stack([np.ones(len(x_train)), x_train])
    beta, *_ = np.linalg.lstsq(design, np.asarray(y_train, float), rcond=None)
    return np.column_stack([np.ones(len(x_test)), x_test]) @ beta


def walk_forward(panel, mode, min_train=MIN_TRAIN):
    outputs, folds = [], []
    for h in HORIZONS:
        end_col, target_col = f"target_end_h{h}", f"target_h{h}"
        z = panel.loc[np.isfinite(panel[target_col]) & panel[end_col].notna()].copy()
        z["fold_month"] = pd.to_datetime(z.decision_date).dt.to_period("M").astype(str)
        for month in sorted(z.fold_month.unique()):
            test = z.loc[z.fold_month.eq(month)].sort_values("decision_date")
            cutoff = pd.Timestamp(test.decision_date.min())
            train = z.loc[(pd.to_datetime(z.decision_date) < cutoff)
                          & (pd.to_datetime(z[end_col]) < cutoff)].copy()
            if len(train) < min_train:
                folds.append({"horizon": h, "fold_month": month, "status": "INSUFFICIENT_TRAIN",
                              "train_n": len(train), "test_n": len(test)})
                continue
            own = ["own_return_1", "own_return_5", "own_return_20"]
            main = own + ["source_a_return", "source_b_return"]
            if mode == "p21":
                main += ["strong_brent_signed"]
                ext = main + ["copper_confirmation_signed"]
                valid_cols = ext
            else:
                ext = main + ["interaction_raw"]
                valid_cols = ext
            tr = train.dropna(subset=valid_cols + [target_col])
            te = test.dropna(subset=valid_cols + [target_col])
            # Preserve matched OOS dates after complete-case filtering.
            if len(tr) < min_train or te.empty:
                folds.append({"horizon": h, "fold_month": month, "status": "INSUFFICIENT_COMPLETE_CASES",
                              "train_n": len(tr), "test_n": len(te)})
                continue
            xb, xe_b = tr[main].to_numpy(float), te[main].to_numpy(float)
            xx, xe_x = tr[ext].to_numpy(float), te[ext].to_numpy(float)
            if mode == "p22":
                mu = tr[["source_a_return", "source_b_return"]].mean().to_numpy(float)
                sd = tr[["source_a_return", "source_b_return"]].std(ddof=0).to_numpy(float)
                # Train-only scaling is applied unchanged to the test fold.
                sd = np.asarray(sd, float)
                if not np.isfinite(sd).all() or (sd == 0).any():
                    sd = np.where(np.isfinite(sd) & (sd != 0), sd, 1.0)
                tr_inter = ((tr.source_a_return.to_numpy(float)-mu[0])/sd[0]) * ((tr.source_b_return.to_numpy(float)-mu[1])/sd[1])
                te_inter = ((te.source_a_return.to_numpy(float)-mu[0])/sd[0]) * ((te.source_b_return.to_numpy(float)-mu[1])/sd[1])
                xx = np.column_stack([xb, tr_inter])
                xe_x = np.column_stack([xe_b, te_inter])
            y = tr[target_col].to_numpy(float)
            pb = ols_predict(xb, y, xe_b)
            px = ols_predict(xx, y, xe_x)
            for i, (_, row) in enumerate(te.iterrows()):
                outputs.append({"horizon": h, "decision_date": row.decision_date,
                                "target_end_date": row[end_col], "actual": float(row[target_col]),
                                "baseline_prediction": float(pb[i]), "extended_prediction": float(px[i]),
                                "train_n": len(tr), "fold_month": month})
            folds.append({"horizon": h, "fold_month": month, "status": "FITTED",
                          "train_n": len(tr), "test_n": len(te),
                          "train_max_target_end": str(tr[end_col].max())})
    pred = pd.DataFrame(outputs)
    if pred.empty:
        raise RuntimeError("No OOS predictions; inspect data gate, target coverage, and training minimum.")
    return pred, pd.DataFrame(folds)


def bootstrap(values, repetitions=BOOTSTRAP_REPS, block=BOOTSTRAP_BLOCK, seed=BOOTSTRAP_SEED):
    x = np.asarray(values, float)
    valid = np.isfinite(x)
    observed = float(np.mean(x[valid])) if valid.any() else np.nan
    if len(x) < 2*block or valid.sum() < 2:
        return {"n": int(valid.sum()), "mean_gain_mse": observed, "ci95_low": np.nan,
                "ci95_high": np.nan, "p_one_sided": np.nan}
    rng = np.random.default_rng(seed)
    n_blocks = int(np.ceil(len(x)/block))
    offsets = np.arange(block)
    out = np.full(repetitions, np.nan)
    for start in range(0, repetitions, 128):
        m = min(128, repetitions-start)
        starts = rng.integers(0, len(x), size=(m, n_blocks))
        idx = ((starts[:, :, None] + offsets[None, None, :]) % len(x)).reshape(m, -1)[:, :len(x)]
        sample = x[idx]
        count = np.isfinite(sample).sum(axis=1)
        out[start:start+m] = np.divide(np.nansum(sample, axis=1), count,
            out=np.full(m, np.nan), where=count > 0)
    out = out[np.isfinite(out)]
    centered = out - observed
    p = (np.count_nonzero(centered >= observed) + 1)/(len(out)+1)
    lo, hi = np.quantile(out, [.025, .975])
    return {"n": int(valid.sum()), "mean_gain_mse": observed, "ci95_low": float(lo),
            "ci95_high": float(hi), "p_one_sided": float(p)}


def evaluate(pred, timeline_dates, repetitions=BOOTSTRAP_REPS, seed_offset=0):
    metrics, annual, five_year, infer = [], [], [], []
    for h, g in pred.groupby("horizon"):
        g = g.sort_values("decision_date").copy()
        lb = np.square(g.actual.to_numpy(float)-g.baseline_prediction.to_numpy(float))
        lx = np.square(g.actual.to_numpy(float)-g.extended_prediction.to_numpy(float))
        mb, mx = float(lb.mean()), float(lx.mean())
        gain = (mb-mx)/mb if mb > 0 else np.nan
        metrics.append({"horizon": int(h), "n": len(g), "baseline_mse": mb,
                        "extended_mse": mx, "relative_mse_reduction": gain})
        g["year"] = pd.to_datetime(g.decision_date).dt.year
        for year, gy in g.groupby("year"):
            y = gy.actual.to_numpy(float)
            b = np.square(y-gy.baseline_prediction.to_numpy(float)).mean()
            e = np.square(y-gy.extended_prediction.to_numpy(float)).mean()
            annual.append({"horizon": int(h), "year": int(year), "n": len(gy),
                           "relative_mse_reduction": (b-e)/b if b > 0 else np.nan})
        g["five_year_start"] = (g.year // 5) * 5
        for start_year, gy in g.groupby("five_year_start"):
            y = gy.actual.to_numpy(float)
            b = np.square(y-gy.baseline_prediction.to_numpy(float)).mean()
            e = np.square(y-gy.extended_prediction.to_numpy(float)).mean()
            five_year.append({"horizon": int(h), "period": f"{int(start_year)}-{int(start_year)+4}",
                              "n": len(gy), "relative_mse_reduction": (b-e)/b if b > 0 else np.nan})
        timeline = pd.DatetimeIndex(pd.to_datetime(timeline_dates)).sort_values().unique()
        delta_timeline = np.full(len(timeline), np.nan)
        positions = {d: i for i, d in enumerate(timeline)}
        for date_value, delta_value in zip(pd.to_datetime(g.decision_date), lb-lx):
            delta_timeline[positions[date_value]] = delta_value
        inf = bootstrap(delta_timeline, repetitions=repetitions, seed=seed_offset+int(h))
        inf.update({"horizon": int(h), "relative_mse_reduction": gain,
                    "mde_met": bool(gain >= MDE), "test_family": "confirmatory" if h == 5 else "secondary"})
        infer.append(inf)
    return pd.DataFrame(metrics), pd.DataFrame(annual), pd.DataFrame(five_year), pd.DataFrame(infer)


def write_outputs(out_dir, report_path, panel, pred, folds, metrics, annual, five_year, inference, meta, label):
    out_dir.mkdir(parents=True, exist_ok=True)
    panel.to_csv(out_dir/"feature_target_panel.csv", index=False)
    pred.to_csv(out_dir/"oos_predictions.csv", index=False)
    metrics.to_csv(out_dir/"oos_metrics.csv", index=False)
    annual.to_csv(out_dir/"annual_oos_metrics.csv", index=False)
    five_year.to_csv(out_dir/"five_year_stability.csv", index=False)
    inference.to_csv(out_dir/"paired_inference.csv", index=False)
    folds.to_csv(out_dir/"fold_log.csv", index=False)
    (out_dir/"run_metadata.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    lines = [f"# Stage 2 / {label} — OOS results", "",
             "Generated by the local user run. Code commit does not imply runtime verification.", "",
             "## OOS metrics", ""]
    for r in metrics.itertuples():
        lines += [f"### H{r.horizon}", f"- N: {r.n}", f"- Baseline MSE: {r.baseline_mse:.8g}",
                  f"- Extended MSE: {r.extended_mse:.8g}",
                  f"- Relative MSE reduction: {r.relative_mse_reduction:.3%}"]
    lines += ["", "## Paired inference", ""]
    for r in inference.itertuples():
        lines += [f"### H{r.horizon}", f"- N: {r.n}",
                  f"- Mean paired MSE gain: {r.mean_gain_mse:.8g}",
                  f"- 95% block CI: [{r.ci95_low:.8g}, {r.ci95_high:.8g}]",
                  f"- Raw one-sided p: {r.p_one_sided:.6g}",
                  f"- MDE >=1%: {'YES' if r.mde_met else 'NO'}"]
    lines += ["", "## Annual stability", ""]
    for r in annual.itertuples():
        lines.append(f"- H{r.horizon} {r.year}: n={r.n}, relative MSE reduction={r.relative_mse_reduction:.3%}")
    lines += ["", "## Five-year stability", ""]
    for r in five_year.itertuples():
        lines.append(f"- H{r.horizon} {r.period}: n={r.n}, relative MSE reduction={r.relative_mse_reduction:.3%}")
    lines += ["", "## Fold log", f"- Fitted: {int(folds.status.eq('FITTED').sum())}",
              f"- Skipped: {int(folds.status.ne('FITTED').sum())}", "",
              "## Review notes", "- H5 is primary; H20 is secondary and cannot rescue H5.",
              "- Batch-level Holm correction must be applied jointly to all three H5 tests.",
              "- SURVIVED requires Holm p<0.05, MSE reduction>=1%, and temporal stability review.",
              ""]
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")


def run_experiment(mode, target_id, output_dir, report_path, repetitions=BOOTSTRAP_REPS, min_train=MIN_TRAIN):
    gate_path = ROOT / "data/gm_dataset/stage2_batch2/stage2_batch2_data_gate.json"
    if not gate_path.exists():
        raise RuntimeError("Batch 2 data gate has not been run. Run stage2_batch2_data_gate first.")
    gate = json.loads(gate_path.read_text(encoding="utf-8"))
    if gate.get("gate_status") != "PASS":
        raise RuntimeError(f"Batch 2 data gate is not PASS: {gate.get('gate_status')}. Review report and gate JSON before modeling.")
    panel, meta, decision_dates = build_panel(PROCESSED, PANEL, mode, target_id)
    gate_meta = gate.get("processed_metadata", {})
    if (gate_meta.get("source_inventory_fingerprint") != meta.get("source_inventory_fingerprint")
            or gate_meta.get("processing_version") != meta.get("processing_version")):
        raise RuntimeError("The approved Data Gate does not match the selected processed database lineage.")
    pred, folds = walk_forward(panel, mode, min_train=min_train)
    metrics, annual, five_year, inference = evaluate(pred, decision_dates, repetitions=repetitions,
        seed_offset=(0 if mode == "p21" else 1000) + (0 if target_id == "IMOEX" else 100))
    write_outputs(output_dir, report_path, panel, pred, folds, metrics, annual, five_year, inference, meta, f"{mode.upper()} {target_id}")
    return {"panel": panel, "pred": pred, "folds": folds, "metrics": metrics,
            "annual": annual, "five_year": five_year, "inference": inference, "metadata": meta}
