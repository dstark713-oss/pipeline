from __future__ import annotations

import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROCESSED = ROOT / "data/gm_dataset/global_macro_processed.sqlite"
PANEL = ROOT / "data/gm_dataset/global_macro_decision_panel.sqlite"
OUT = ROOT / "data/gm_dataset/stage2_batch3"
REPORT = ROOT / "docs/research/global_macro_trading/reports/stage2_batch3_results.md"
MIN_TRAIN = 756
HORIZONS = (5, 20)
MDE = 0.01
BOOTSTRAP_REPS = 9999
BOOTSTRAP_BLOCK = 40
BOOTSTRAP_SEED = 29
MAX_AGE_DAYS = 3
RELATIONS = (
    {"id": "P3-A", "source": "NASDAQ100_INDEX", "target": "SP500_INDEX"},
    {"id": "P3-B", "source": "BTCUSDT_SPOT", "target": "SP500_INDEX"},
    {"id": "P3-C", "source": "ETHUSDT_SPOT", "target": "BTCUSDT_SPOT"},
)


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
    returns = np.full(len(usable), np.nan)
    if len(usable) > 1:
        ok = (segments[1:] == segments[:-1]) & (closes[1:] > 0) & (closes[:-1] > 0)
        idx = np.flatnonzero(ok) + 1
        returns[idx] = np.log(closes[idx] / closes[idx - 1])
    return {"dates": dates, "close": closes, "segments": segments, "returns": returns}


def prior_index(series, decision):
    return int(series["dates"].searchsorted(pd.Timestamp(decision), side="left") - 1)


def trailing_sum(series, decision, window):
    prior = prior_index(series, decision)
    start = prior - window + 1
    if start < 1:
        return np.nan
    x = series["returns"][start:prior + 1]
    if len(x) != window or not np.isfinite(x).all():
        return np.nan
    # Require the return window to remain within one continuity segment.
    if not np.all(series["segments"][start-1:prior+1] == series["segments"][start-1]):
        return np.nan
    return float(np.sum(x))


def forward_target(series, decision, horizon):
    dates, returns, segments = series["dates"], series["returns"], series["segments"]
    start = int(dates.searchsorted(pd.Timestamp(decision), side="left"))
    prior, end = start - 1, start + horizon - 1
    if prior < 0 or end >= len(dates):
        return np.nan, None
    x = returns[start:end + 1]
    if len(x) != horizon or not np.isfinite(x).all():
        return np.nan, None
    seg = segments[prior:end + 1]
    if len(seg) != horizon + 1 or not np.all(seg == seg[0]):
        return np.nan, None
    return float(np.sum(x)), dates[end].strftime("%Y-%m-%d")


def build_panel(processed_path, panel_path, relation):
    source_id, target_id = relation["source"], relation["target"]
    with closing(readonly(processed_path)) as c:
        pm = metadata(c)
        available = {r[0] for r in c.execute("SELECT instrument_id FROM instruments")}
        missing = {source_id, target_id} - available
        if missing:
            raise ValueError(f"Missing required instrument IDs: {sorted(missing)}")
        source, target = load_series(c, source_id), load_series(c, target_id)
    with closing(readonly(panel_path)) as c:
        dm = metadata(c)
        decision_dates = [r[0] for r in c.execute("SELECT decision_date FROM decision_points ORDER BY decision_date")]
    if pm.get("processing_version") != dm.get("source_processing_version"):
        raise ValueError("Processed/panel processing_version mismatch")
    for key in ("sample_upper_bound_inclusive", "source_inventory_fingerprint"):
        panel_key = key
        if pm.get(key) != dm.get(panel_key):
            raise ValueError(f"Processed/panel lineage mismatch: {key}")
    rows = []
    for decision in decision_dates:
        d = pd.Timestamp(decision)
        si, ti = prior_index(source, d), prior_index(target, d)
        sdate = source["dates"][si] if si >= 0 else pd.NaT
        tdate = target["dates"][ti] if ti >= 0 else pd.NaT
        sage = (d - sdate).days if pd.notna(sdate) else np.nan
        tage = (d - tdate).days if pd.notna(tdate) else np.nan
        if si < 0 or ti < 0 or sage > MAX_AGE_DAYS or tage > MAX_AGE_DAYS:
            continue
        own = [trailing_sum(target, decision, h) for h in (1, 5, 20)]
        src_h1 = trailing_sum(source, decision, 1)
        src_h5 = trailing_sum(source, decision, 5)
        targets = {h: forward_target(target, decision, h) for h in HORIZONS}
        rows.append({
            "relation_id": relation["id"], "source_id": source_id, "target_id": target_id,
            "decision_date": decision, "source_observation_date": sdate.strftime("%Y-%m-%d"),
            "target_observation_date": tdate.strftime("%Y-%m-%d"),
            "source_age_days": sage, "target_feature_age_days": tage,
            "own_return_1": own[0], "own_return_5": own[1], "own_return_20": own[2],
            "source_return_1": src_h1, "source_return_5": src_h5,
            "target_h5": targets[5][0], "target_end_h5": targets[5][1],
            "target_h20": targets[20][0], "target_end_h20": targets[20][1],
        })
    panel = pd.DataFrame(rows)
    meta = {"processing_version": pm.get("processing_version"),
            "source_inventory_fingerprint": pm.get("source_inventory_fingerprint"),
            "sample_upper_bound_inclusive": pm.get("sample_upper_bound_inclusive"),
            "decision_timestamp_rule": dm.get("decision_timestamp_rule"),
            "relation": relation, "max_feature_age_days": MAX_AGE_DAYS,
            "feature_semantics": "Daily close log returns; only observations strictly before decision date."}
    return panel, meta, decision_dates


def ols_predict(x_train, y_train, x_test):
    design = np.column_stack([np.ones(len(x_train)), np.asarray(x_train, float)])
    beta, *_ = np.linalg.lstsq(design, np.asarray(y_train, float), rcond=None)
    return np.column_stack([np.ones(len(x_test)), np.asarray(x_test, float)]) @ beta


def walk_forward(panel, min_train=MIN_TRAIN):
    outputs, folds = [], []
    for h in HORIZONS:
        target_col, end_col = f"target_h{h}", f"target_end_h{h}"
        z = panel.loc[np.isfinite(panel[target_col]) & panel[end_col].notna()].copy()
        z["fold_month"] = pd.to_datetime(z.decision_date).dt.to_period("M").astype(str)
        baseline_cols = ["own_return_1", "own_return_5", "own_return_20", "source_return_1"]
        extended_cols = baseline_cols + ["source_return_5"]
        for month in sorted(z.fold_month.unique()):
            test = z.loc[z.fold_month.eq(month)].sort_values("decision_date")
            cutoff = pd.Timestamp(test.decision_date.min())
            train = z.loc[(pd.to_datetime(z.decision_date) < cutoff)
                          & (pd.to_datetime(z[end_col]) < cutoff)].copy()
            tr = train.dropna(subset=extended_cols + [target_col])
            te = test.dropna(subset=extended_cols + [target_col])
            status = "FITTED"
            if len(tr) < min_train or te.empty:
                status = "INSUFFICIENT_COMPLETE_CASES"
                folds.append({"horizon": h, "fold_month": month, "status": status,
                              "train_n": len(tr), "test_n": len(te)})
                continue
            y = tr[target_col].to_numpy(float)
            pb = ols_predict(tr[baseline_cols].to_numpy(float), y, te[baseline_cols].to_numpy(float))
            px = ols_predict(tr[extended_cols].to_numpy(float), y, te[extended_cols].to_numpy(float))
            for i, (_, row) in enumerate(te.iterrows()):
                outputs.append({"horizon": h, "decision_date": row.decision_date,
                    "target_end_date": row[end_col], "actual": float(row[target_col]),
                    "baseline_prediction": float(pb[i]), "extended_prediction": float(px[i]),
                    "train_n": len(tr), "fold_month": month})
            folds.append({"horizon": h, "fold_month": month, "status": status,
                         "train_n": len(tr), "test_n": len(te),
                         "train_max_target_end": str(tr[end_col].max())})
    pred = pd.DataFrame(outputs)
    if pred.empty:
        raise RuntimeError("No OOS predictions. Check data gate, coverage, and MIN_TRAIN.")
    return pred, pd.DataFrame(folds)


def block_bootstrap(values, repetitions=BOOTSTRAP_REPS, block=BOOTSTRAP_BLOCK, seed=BOOTSTRAP_SEED):
    x = np.asarray(values, float)
    observed = float(np.nanmean(x))
    if len(x) < 2*block or np.isfinite(x).sum() < 2:
        return {"n": int(np.isfinite(x).sum()), "mean_gain_mse": observed,
                "ci95_low": np.nan, "ci95_high": np.nan, "p_one_sided": np.nan}
    rng = np.random.default_rng(seed)
    n_blocks = int(np.ceil(len(x)/block))
    offsets = np.arange(block)
    boot = np.full(repetitions, np.nan)
    for k in range(repetitions):
        starts = rng.integers(0, len(x), n_blocks)
        idx = ((starts[:, None] + offsets[None, :]) % len(x)).reshape(-1)[:len(x)]
        sample = x[idx]
        if np.isfinite(sample).any():
            boot[k] = np.nanmean(sample)
    valid = boot[np.isfinite(boot)]
    centered = valid - observed
    p = (np.count_nonzero(centered >= observed) + 1)/(len(valid)+1)
    lo, hi = np.quantile(valid, [.025, .975])
    return {"n": int(np.isfinite(x).sum()), "mean_gain_mse": observed,
            "ci95_low": float(lo), "ci95_high": float(hi), "p_one_sided": float(p)}


def holm(p_values, family_size=3):
    p = np.asarray(p_values, float)
    out = np.full(len(p), np.nan)
    valid = np.flatnonzero(np.isfinite(p))
    order = valid[np.argsort(p[valid])]
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (family_size-rank)*p[idx])
        out[idx] = min(1.0, running)
    return out.tolist()


def evaluate(pred, decision_dates, repetitions=BOOTSTRAP_REPS):
    metrics, inference, annual, stability = [], [], [], []
    timeline = pd.DatetimeIndex(pd.to_datetime(decision_dates)).sort_values().unique()
    pos = {d:i for i,d in enumerate(timeline)}
    for h, g in pred.groupby("horizon"):
        g = g.sort_values("decision_date")
        y = g.actual.to_numpy(float)
        lb = np.square(y-g.baseline_prediction.to_numpy(float))
        lx = np.square(y-g.extended_prediction.to_numpy(float))
        mb, mx = float(lb.mean()), float(lx.mean())
        rel = (mb-mx)/mb if mb > 0 else np.nan
        metrics.append({"horizon": int(h), "n": len(g), "baseline_mse": mb,
                       "extended_mse": mx, "relative_mse_reduction": rel})
        delta = np.full(len(timeline), np.nan)
        for date, gain in zip(pd.to_datetime(g.decision_date), lb-lx):
            delta[pos[date]] = gain
        inf = block_bootstrap(delta, repetitions=repetitions, seed=BOOTSTRAP_SEED+int(h))
        inf.update({"horizon": int(h), "relative_mse_reduction": rel,
                    "mde_met": bool(rel >= MDE)})
        inference.append(inf)
        g = g.assign(year=pd.to_datetime(g.decision_date).dt.year)
        for year, gy in g.groupby("year"):
            b=np.mean((gy.actual-gy.baseline_prediction)**2); e=np.mean((gy.actual-gy.extended_prediction)**2)
            annual.append({"horizon":int(h),"year":int(year),"n":len(gy),"relative_mse_reduction":(b-e)/b if b else np.nan})
        g = g.assign(period=(g.year//5)*5)
        for start, gy in g.groupby("period"):
            b=np.mean((gy.actual-gy.baseline_prediction)**2); e=np.mean((gy.actual-gy.extended_prediction)**2)
            stability.append({"horizon":int(h),"period":f"{int(start)}-{int(start)+4}","n":len(gy),"relative_mse_reduction":(b-e)/b if b else np.nan})
    return pd.DataFrame(metrics), pd.DataFrame(inference), pd.DataFrame(annual), pd.DataFrame(stability)


def run_relation(relation, processed, decision_panel, output_root, report_root, reps, min_train):
    gate_path = output_root / "stage2_batch3_data_gate.json"
    if not gate_path.exists():
        raise RuntimeError("Batch 3 data gate missing. Run stage2_batch3_data_gate first.")
    gate=json.loads(gate_path.read_text(encoding="utf-8"))
    if gate.get("gate_status")!="PASS":
        raise RuntimeError(f"Batch 3 gate is not PASS: {gate.get('gate_status')}")
    panel, meta, decisions = build_panel(processed, decision_panel, relation)
    gate_fingerprint = gate.get("processing_metadata", {}).get("source_inventory_fingerprint")
    current_fingerprint = meta.get("source_inventory_fingerprint")
    if gate_fingerprint != current_fingerprint:
        raise RuntimeError(
            "Data gate fingerprint differs from current processed DB: "
            f"gate={gate_fingerprint!r}, current={current_fingerprint!r}. "
            "Regenerate the focused Data Gate against the same processed DB."
        )
    pred, folds=walk_forward(panel,min_train)
    metrics,inference,annual,stability=evaluate(pred,decisions,reps)
    d=output_root/relation["id"].lower()
    d.mkdir(parents=True,exist_ok=True)
    panel.to_csv(d/"feature_target_panel.csv",index=False)
    pred.to_csv(d/"oos_predictions.csv",index=False)
    folds.to_csv(d/"fold_log.csv",index=False)
    metrics.to_csv(d/"oos_metrics.csv",index=False)
    inference.to_csv(d/"paired_inference.csv",index=False)
    annual.to_csv(d/"annual_oos_metrics.csv",index=False)
    stability.to_csv(d/"five_year_stability.csv",index=False)
    (d/"run_metadata.json").write_text(json.dumps(meta,indent=2,default=str),encoding="utf-8")
    return {"relation":relation,"panel":panel,"pred":pred,"folds":folds,"metrics":metrics,"inference":inference,"annual":annual,"stability":stability,"meta":meta}


def main():
    p=argparse.ArgumentParser(description="Stage 2 Batch 3 relative reaction speed fixed OOS experiment")
    p.add_argument("--processed-db",type=Path,default=PROCESSED)
    p.add_argument("--decision-panel-db",type=Path,default=PANEL)
    p.add_argument("--output-root",type=Path,default=OUT)
    p.add_argument("--report",type=Path,default=REPORT)
    p.add_argument("--bootstrap-repetitions",type=int,default=BOOTSTRAP_REPS)
    p.add_argument("--min-train",type=int,default=MIN_TRAIN)
    a=p.parse_args()
    results=[]
    for relation in RELATIONS:
        results.append(run_relation(relation,a.processed_db,a.decision_panel_db,a.output_root,a.report.parent,a.bootstrap_repetitions,a.min_train))
    # Three fixed H5 confirmatory hypotheses; Holm adjustment across the full family.
    primary=[]
    for r in results:
        row=r["inference"].loc[r["inference"].horizon.eq(5)].iloc[0]
        primary.append(float(row.p_one_sided))
    adjusted=holm(primary)
    lines=["# Stage 2 / Batch 3 — relative reaction speed results","","Generated by local run; no result is inferred from code/commit alone.","","## Confirmatory H5 family",""]
    for r,praw,padj in zip(results,primary,adjusted):
        m=r["metrics"].loc[r["metrics"].horizon.eq(5)].iloc[0]
        lines += [f"### {r['relation']['id']} {r['relation']['source']} → {r['relation']['target']}",
                  f"- OOS N: {int(m.n)}","- Baseline MSE: %.8g"%m.baseline_mse,
                  "- Extended MSE: %.8g"%m.extended_mse,
                  f"- Relative MSE reduction: {100*m.relative_mse_reduction:.3f}%",
                  "- Raw bootstrap p: %.6g"%praw,"- Holm adjusted p: %.6g"%padj,
                  "- Primary statistical gate: %s"%("PASS" if (m.relative_mse_reduction>=MDE and padj<0.05) else "KILLED"),
                  "- MDE 1%%: %s"%("PASS" if m.relative_mse_reduction>=MDE else "FAIL"),""]
    lines += ["## Secondary H20","","H20 is secondary and cannot rescue a failed H5 primary.",""]
    for r in results:
        m=r["metrics"].loc[r["metrics"].horizon.eq(20)].iloc[0]
        lines.append(f"- {r['relation']['id']}: n={int(m.n)}, relative MSE reduction={m.relative_mse_reduction:.3%}")
    lines += ["","## Verdict criteria","",
        "A relation is KILLED if either H5 relative OOS MSE reduction <1% or Holm-adjusted p>=0.05. If both pass, label it STATISTICAL_PASS_PENDING_STABILITY_REVIEW; only after the pre-registered annual/five-year diagnostics are reviewed can it be called SURVIVED. A data-invalid run receives no verdict.","",
        "## Stability",""]
    for r in results:
        for x in r["stability"].loc[r["stability"].horizon.eq(5)].itertuples():
            lines.append(f"- {r['relation']['id']} {x.period}: n={x.n}, relative MSE reduction={x.relative_mse_reduction:.3%}")
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text("\n".join(lines),encoding="utf-8")
    print(f"Batch 3 complete: {a.report}")


if __name__=="__main__":
    main()
