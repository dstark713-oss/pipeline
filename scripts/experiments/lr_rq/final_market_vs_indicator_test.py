"""Final fixed-pair attribution test: market regime vs LR indicator failure.

Reads the existing PIT TOP50 observation parquet. No regression recalculation,
parameter sweep, production registration, or experiment-result commits.
Primary pair fixed ex ante: slope_60 / fwd_20; R² >= 0.50 is tested incrementally.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
WINDOW, HORIZON, R2_GATE = 60, 20, 0.50
HAC_LAG = HORIZON - 1
MIN_N = 10
PERIODS = (
    ("2005-2009", "2005-01-01", "2010-01-01"),
    ("2010-2014", "2010-01-01", "2015-01-01"),
    ("2015-2019", "2015-01-01", "2020-01-01"),
    ("2020-2021", "2020-01-01", "2022-01-01"),
    ("2022-2023", "2022-01-01", "2024-01-01"),
    ("2024-2026", "2024-01-01", "2027-01-01"),
)
METRICS = (
    "market_ew_return", "market_median_return", "market_positive_breadth",
    "positive_slope_return", "negative_slope_return",
    "positive_excess_vs_market", "negative_excess_vs_market",
    "positive_minus_negative", "ic_spearman", "top_bottom_spread",
    "r2_gate_return", "r2_gate_incremental",
)


def parse_args():
    p = argparse.ArgumentParser(description="Final PIT TOP50 LR attribution test.")
    p.add_argument("--observations", type=Path,
                   default=ROOT / "data/interim/lr_rq/lr_rq_observations.parquet")
    p.add_argument("--output-dir", type=Path, default=ROOT / "data/interim/lr_rq")
    return p.parse_args()


def hac_mean_tstat(values: pd.Series, max_lag: int):
    x = pd.to_numeric(values, errors="coerce").to_numpy(dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < max(10, max_lag + 2):
        return np.nan, np.nan, n
    centered = x - x.mean()
    lrv = float(np.dot(centered, centered) / n)
    for lag in range(1, min(max_lag, n - 1) + 1):
        gamma = float(np.dot(centered[lag:], centered[:-lag]) / n)
        lrv += 2.0 * (1.0 - lag / (max_lag + 1.0)) * gamma
    if not np.isfinite(lrv) or lrv <= 0:
        return float(x.mean()), np.nan, n
    se = np.sqrt(lrv / n)
    return float(x.mean()), float(x.mean() / se), n


def one_day(g: pd.DataFrame):
    g = g.replace([np.inf, -np.inf], np.nan).dropna(subset=["slope", "forward"])
    n = len(g)
    if n < MIN_N:
        return None
    slope, ret = g["slope"], g["forward"]
    pos, neg = slope > 0, slope < 0
    market = float(ret.mean())
    pos_mean = float(ret[pos].mean()) if pos.any() else np.nan
    neg_mean = float(ret[neg].mean()) if neg.any() else np.nan
    ranks = slope.rank(method="average")
    q = max(1, int(np.ceil(n * 0.20)))
    top = ret.loc[ranks.nlargest(q).index]
    bottom = ret.loc[ranks.nsmallest(q).index]
    ic = slope.rank(method="average").corr(ret.rank(method="average"))
    gated = pos & (g["r2"] >= R2_GATE)
    gate_mean = float(ret[gated].mean()) if gated.any() else np.nan
    return {
        "n": n, "positive_slope_n": int(pos.sum()),
        "negative_slope_n": int(neg.sum()), "r2_gate_n": int(gated.sum()),
        "market_ew_return": market, "market_median_return": float(ret.median()),
        "market_positive_breadth": float((ret > 0).mean()),
        "positive_slope_return": pos_mean, "negative_slope_return": neg_mean,
        "positive_excess_vs_market": pos_mean - market if np.isfinite(pos_mean) else np.nan,
        "negative_excess_vs_market": neg_mean - market if np.isfinite(neg_mean) else np.nan,
        "positive_minus_negative": pos_mean - neg_mean
            if np.isfinite(pos_mean) and np.isfinite(neg_mean) else np.nan,
        "ic_spearman": float(ic) if pd.notna(ic) else np.nan,
        "top_bottom_spread": float(top.mean() - bottom.mean()),
        "r2_gate_return": gate_mean,
        # Paired: both portfolios are evaluated on the same date and PIT cohort.
        "r2_gate_incremental": gate_mean - pos_mean
            if np.isfinite(gate_mean) and np.isfinite(pos_mean) else np.nan,
    }


def summarize(frame: pd.DataFrame, label: str):
    rows = []
    frame = frame.sort_values("date")
    for metric in METRICS:
        mean, tstat, n = hac_mean_tstat(frame[metric], HAC_LAG)
        rows.append({
            "period": label, "metric": metric, "mean_daily": mean,
            "hac_tstat_lag_19": tstat, "n_days": n,
            "median_daily_universe_n": float(frame["n"].median()),
        })
    return rows


def main():
    args = parse_args()
    if not args.observations.exists():
        raise FileNotFoundError(f"Missing {args.observations}; run test_linear_regression.py first.")
    args.output_dir.mkdir(parents=True, exist_ok=True)

    print("[1/4] Reading existing parquet; no regression recalculation.", flush=True)
    raw = pd.read_parquet(args.observations)
    required = {"date", "secid", f"slope_{WINDOW}", f"r2_{WINDOW}", f"fwd_{HORIZON}"}
    missing = required - set(raw.columns)
    if missing:
        raise ValueError(f"Missing observation columns: {sorted(missing)}")
    data = raw[["date", "secid", f"slope_{WINDOW}", f"r2_{WINDOW}", f"fwd_{HORIZON}"]].copy()
    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["slope"] = pd.to_numeric(data[f"slope_{WINDOW}"], errors="coerce")
    data["r2"] = pd.to_numeric(data[f"r2_{WINDOW}"], errors="coerce")
    data["forward"] = pd.to_numeric(data[f"fwd_{HORIZON}"], errors="coerce")
    data = data.replace([np.inf, -np.inf], np.nan).dropna(subset=["date", "secid", "slope", "forward"])
    if data.duplicated(["date", "secid"]).any():
        raise ValueError("Duplicate date/secid rows; refusing ambiguous cross-sections.")
    print(f"valid PIT rows={len(data):,}; dates={data.date.nunique():,}", flush=True)

    print("[2/4] Computing fixed 60-session / 20-session daily attribution.", flush=True)
    rows = []
    for date, group in data.groupby("date", sort=True):
        result = one_day(group)
        if result is not None:
            result["date"] = date
            rows.append(result)
    daily = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    if daily.empty:
        raise RuntimeError("No dates meet the minimum cross-sectional size.")
    print(f"usable daily cross-sections={len(daily):,}", flush=True)

    print("[3/4] Computing full-history and fixed subperiod HAC summaries.", flush=True)
    full_summary = pd.DataFrame(summarize(daily, "FULL"))
    period_rows = []
    for label, start, end in PERIODS:
        part = daily[(daily.date >= start) & (daily.date < end)]
        if not part.empty:
            period_rows.extend(summarize(part, label))
    period_summary = pd.DataFrame(period_rows)

    final = daily[(daily.date >= "2024-01-01") & (daily.date < "2027-01-01")]
    if final.empty:
        raise RuntimeError("No 2024-2026 observations; requested attribution unavailable.")
    final_metrics = {r["metric"]: r for r in summarize(final, "2024-2026")}
    market = final_metrics["market_ew_return"]
    excess = final_metrics["positive_excess_vs_market"]
    ic = final_metrics["ic_spearman"]
    spread = final_metrics["top_bottom_spread"]
    market_weak = market["mean_daily"] < 0 and market["hac_tstat_lag_19"] <= -1.96
    indicator_bad = (
        excess["mean_daily"] < 0 and excess["hac_tstat_lag_19"] <= -1.96
    ) or (
        ic["mean_daily"] < 0 and ic["hac_tstat_lag_19"] <= -1.96
    ) or (
        spread["mean_daily"] < 0 and spread["hac_tstat_lag_19"] <= -1.96
    )
    if market_weak and indicator_bad:
        diagnosis = "BOTH_MARKET_WEAKNESS_AND_INDICATOR_UNDERPERFORMANCE"
    elif indicator_bad:
        diagnosis = "INDICATOR_UNDERPERFORMANCE"
    elif market_weak:
        diagnosis = "MARKET_WEAKNESS_WITHOUT_SIGNIFICANT_INDICATOR_FAILURE"
    else:
        diagnosis = "INCONCLUSIVE_OR_NO_SIGNIFICANT_FAILURE"

    print("[4/4] Writing local outputs only; no experiment results are committed.", flush=True)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "daily": args.output_dir / "lr_rq_final_daily.csv",
        "periods": args.output_dir / "lr_rq_final_periods.csv",
        "full_summary": args.output_dir / "lr_rq_final_summary.csv",
        "diagnosis": args.output_dir / "lr_rq_final_diagnosis.json",
    }
    daily.to_csv(paths["daily"], index=False, encoding="utf-8-sig")
    period_summary.to_csv(paths["periods"], index=False, encoding="utf-8-sig")
    full_summary.to_csv(paths["full_summary"], index=False, encoding="utf-8-sig")
    payload = {
        "experiment": "pit_top50_lr_final_market_vs_indicator_attribution",
        "primary_pair": {"window": WINDOW, "horizon": HORIZON},
        "r2_gate": R2_GATE, "hac_lag": HAC_LAG,
        "diagnosis_2024_2026": diagnosis,
        "decision_logic": {
            "market_weak": "PIT50 equal-weight forward return < 0 and HAC t <= -1.96",
            "indicator_underperformance": "positive-slope excess vs same-day PIT50 mean, or IC, or top-bottom spread is negative with HAC t <= -1.96",
            "warning": "Fixed-pair attribution screen, not a portfolio backtest or causal proof.",
        },
        "metrics_2024_2026": {
            k: {"mean_daily": v["mean_daily"], "hac_tstat_lag_19": v["hac_tstat_lag_19"], "n_days": v["n_days"]}
            for k, v in final_metrics.items()
        },
        "r2_gate_note": "r2_gate_incremental is the paired daily return difference versus all positive-slope names on the same date.",
        "outputs": {k: str(v) for k, v in paths.items() if k != "diagnosis"},
    }
    paths["diagnosis"].write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Diagnosis: {diagnosis}", flush=True)
    for name, path in paths.items():
        print(f"{name}: {path}", flush=True)


if __name__ == "__main__":
    main()
