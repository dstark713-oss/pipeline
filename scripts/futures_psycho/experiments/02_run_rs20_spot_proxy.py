from __future__ import annotations

"""H-FP-001 RS20 spot-proxy experiment. Run locally by the repository owner."""

import argparse
import json
import math
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[3]
CFG = ROOT / "data" / "futures_psycho" / "rs20_experiment_config.json"


def load_cfg():
    return json.loads(CFG.read_text(encoding="utf-8"))


def iss_rows(url):
    all_rows = []
    start = 0
    page_size = 1000
    page = 0
    while True:
        separator = "&" if "?" in url else "?"
        page_url = f"{url}{separator}limit={page_size}&start={start}"
        req = urllib.request.Request(page_url, headers={"User-Agent": "FuturesPsychoResearch/1.0"})
        print(f"MOEX ISS: requesting page {page + 1}, start={start}, limit={page_size} ...", flush=True)
        try:
            with urllib.request.urlopen(req, timeout=20) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            raise RuntimeError(f"MOEX ISS request failed at start={start}: {exc}") from exc
        block = payload.get("securities", {})
        cols, rows = block.get("columns", []), block.get("data", [])
        if not cols:
            raise RuntimeError("MOEX ISS response has no securities columns.")
        if not rows:
            break
        all_rows.extend(dict(zip(cols, row)) for row in rows)
        page += 1
        print(f"MOEX ISS: received {len(rows)} rows; total={len(all_rows)}", flush=True)
        start += len(rows)
        if len(rows) < page_size:
            break
    if not all_rows:
        raise RuntimeError("MOEX ISS returned no FORTS securities.")
    return all_rows


def prepare_universe(cfg):
    panel_path = ROOT / cfg["panel_path"]
    if not panel_path.exists():
        raise FileNotFoundError(panel_path)
    print(f"Reading only required columns from {panel_path} ...", flush=True)
    panel = pd.read_parquet(panel_path, columns=["instrument_id", "observation_date", "close"])
    prefix = cfg["universe"]["stock_prefix"]
    stock = panel.loc[panel["instrument_id"].astype(str).str.startswith(prefix)].copy()
    panel_tickers = set(stock["instrument_id"].astype(str).str.removeprefix(prefix).str.upper())
    print(f"Panel stock tickers found: {len(panel_tickers)}", flush=True)
    aliases = cfg["universe"]["ticker_aliases"]
    contracts = {}
    raw = iss_rows(cfg["universe"]["iss_endpoint"])
    for row in raw:
        asset = str(row.get("ASSETCODE") or "").strip().upper()
        secid = str(row.get("SECID") or "").strip().upper()
        if not asset or not secid:
            continue
        ticker = aliases.get(asset, asset)
        if ticker not in panel_tickers:
            continue
        contracts.setdefault(ticker, []).append({
            "secid": secid,
            "shortname": row.get("SHORTNAME"),
            "secname": row.get("SECNAME")
        })
    print(f"Matched {len(contracts)} unique stock underlyings; counting panel observations ...", flush=True)
    eligible, rejected = [], []
    stock["_date"] = pd.to_datetime(stock["observation_date"], errors="coerce")
    stock_groups = {key: group for key, group in stock.groupby("instrument_id", sort=False)}
    for index, (ticker, rows) in enumerate(sorted(contracts.items()), start=1):
        g = stock_groups.get(prefix + ticker)
        if g is None:
            g = stock.iloc[0:0]
        g = g.dropna(subset=["_date", "close"])
        n = int(g["close"].gt(0).sum())
        item = {"ticker": ticker, "instrument_id": prefix + ticker,
                "forts_contracts": sorted({r["secid"] for r in rows}),
                "observations": n,
                "first_date": g["_date"].min().date().isoformat() if n else None,
                "last_date": g["_date"].max().date().isoformat() if n else None}
        if n >= int(cfg["universe"]["minimum_observations"]):
            eligible.append(item)
        else:
            rejected.append({**item, "reason": "insufficient_panel_history"})
        if index % 10 == 0 or index == len(contracts):
            print(f"Panel coverage checked: {index}/{len(contracts)}", flush=True)
    result = {
        "experiment_id": cfg["experiment_id"],
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": "Current MOEX ISS FORTS session securities intersected with observed MOEX stock panel",
        "iss_contract_rows": len(raw),
        "unique_stock_underlyings_matched": len(contracts),
        "eligible_unique_stock_tickers": len(eligible),
        "eligible_tickers": eligible,
        "rejected_tickers": rejected,
        "panel_tickers_without_current_forts_match": sorted(panel_tickers - set(contracts)),
        "interpretation": "Current listing snapshot only; no historical listing reconstruction. Multiple series collapse to one underlying."
    }
    out = ROOT / cfg["universe"]["frozen_file"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Frozen universe:", out)
    print("ISS contract rows:", len(raw))
    print("Unique stock underlyings matched:", len(contracts))
    print("Eligible tickers:", len(eligible))
    print(", ".join(x["ticker"] for x in eligible))
    print("No statistical test was run.")
    return result


def holm(p):
    p = np.asarray(p, dtype=float)
    order = np.argsort(p)
    out, running = np.ones(len(p)), 0.0
    for rank, idx in enumerate(order):
        running = max(running, min(1.0, (len(p) - rank) * p[idx]))
        out[idx] = running
    return out.tolist()


def bootstrap_mean(x, block, reps, rng):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) < max(10, 2 * block):
        return float(np.mean(x)) if len(x) else None, None, None, 1.0
    n = len(x)
    count = math.ceil(n / block)
    starts = rng.integers(0, n - block + 1, size=(reps, count))
    offsets = np.arange(block)
    indices = (starts[:, :, None] + offsets).reshape(reps, -1)[:, :n]
    sims = x[indices].mean(axis=1)
    centered = x - x.mean()
    null = centered[indices].mean(axis=1)
    return float(x.mean()), float(np.quantile(sims, .05)), float(np.quantile(sims, .95)), float((1 + (null >= x.mean()).sum()) / (reps + 1))


def random_top_n_mean(values, top_n, draws, rng):
    values = np.asarray(values, dtype=float)
    n = len(values)
    k = min(top_n, n)
    if k == n:
        return float(values.mean())
    keys = rng.random((draws, n))
    selected = np.argpartition(keys, kth=k - 1, axis=1)[:, :k]
    return float(values[selected].mean(axis=1).mean())


def select_non_overlapping_cohorts(portfolio):
    """Purge overlapping forward windows at the portfolio cross-section level."""
    if portfolio.empty:
        return portfolio.copy()
    chosen, next_entry = [], None
    for row in portfolio.sort_values("date").to_dict("records"):
        if next_entry is None or row["date"] >= next_entry:
            chosen.append(row)
            next_entry = row["max_fwd_end_date"]
    return pd.DataFrame(chosen)


def metrics(r, periods_per_year):
    r = np.asarray(r, dtype=float)
    r = r[np.isfinite(r)]
    if len(r) < 2:
        return {k: None for k in ("sharpe", "calmar", "cagr", "mdd", "volatility")}
    r = np.clip(r, -.999999, None)
    eq = np.cumprod(1 + r)
    peak = np.maximum.accumulate(np.r_[1.0, eq])[1:]
    mdd = float(np.min(eq / peak - 1))
    sd = float(np.std(r, ddof=1))
    vol = sd * math.sqrt(periods_per_year)
    sharpe = float(np.mean(r) / sd * math.sqrt(periods_per_year)) if sd else None
    years = len(r) / periods_per_year
    cagr = float(eq[-1] ** (1 / years) - 1) if eq[-1] > 0 else None
    calmar = float(cagr / abs(mdd)) if cagr is not None and mdd < 0 else (0.0 if cagr is not None else None)
    return {"sharpe": sharpe, "calmar": calmar, "cagr": cagr, "mdd": mdd, "volatility": vol}


def run(cfg):
    frozen_path = ROOT / cfg["universe"]["frozen_file"]
    if not frozen_path.exists():
        raise FileNotFoundError("Run --prepare-universe first and inspect/push the frozen ticker list.")
    universe = json.loads(frozen_path.read_text(encoding="utf-8"))
    if not universe["eligible_tickers"]:
        raise RuntimeError("No eligible stock underlyings.")
    frame = pd.read_parquet(ROOT / cfg["panel_path"], columns=["instrument_id", "observation_date", "close", "continuity_segment"])
    frame["observation_date"] = pd.to_datetime(frame["observation_date"], errors="coerce").dt.normalize()
    frame["close"] = pd.to_numeric(frame["close"], errors="coerce")
    frame["continuity_segment"] = pd.to_numeric(frame["continuity_segment"], errors="coerce")
    frame = frame.dropna(subset=["observation_date", "close", "continuity_segment"])
    allowed = {x["ticker"] for x in universe["eligible_tickers"]}
    is_stock = frame["instrument_id"].astype(str).str.startswith(cfg["universe"]["stock_prefix"])
    stock_ticker = frame["instrument_id"].astype(str).str.removeprefix(cfg["universe"]["stock_prefix"])
    frame = frame.loc[~is_stock | stock_ticker.isin(allowed)].copy()
    pieces = []
    for _, g in frame.sort_values(["instrument_id", "observation_date"]).groupby("instrument_id"):
        g = g.copy()
        lb = int(cfg["signal"]["lookback"])
        g["score"] = np.log(g["close"] / g["close"].shift(lb))
        g.loc[g["continuity_segment"].ne(g["continuity_segment"].shift(lb)), "score"] = np.nan
        for h in cfg["signal"]["horizons"]:
            g[f"fwd_{h}"] = np.log(g["close"].shift(-h) / g["close"])
            g[f"fwd_end_{h}"] = g["observation_date"].shift(-h)
            continuity_ok = g["continuity_segment"].eq(g["continuity_segment"].shift(-h))
            g.loc[~continuity_ok, [f"fwd_{h}", f"fwd_end_{h}"]] = np.nan
        pieces.append(g)
    frame = pd.concat(pieces, ignore_index=True)
    dates = np.array(sorted(frame["observation_date"].dropna().unique()))
    split = max(1, int(len(dates) * (1 - cfg["evaluation"]["oos_fraction"])))
    oos_start = pd.Timestamp(dates[min(split, len(dates) - 1)])
    frame = frame.loc[frame["observation_date"] >= oos_start]
    horizons = cfg["signal"]["horizons"]
    rng = np.random.default_rng(cfg["evaluation"]["seed"])
    reps, block = cfg["evaluation"]["bootstrap_replicates"], cfg["evaluation"]["bootstrap_block_length"]
    min_cs, top_n = cfg["evaluation"]["minimum_cross_section"], cfg["signal"]["top_n"]
    cached, pvals = {}, []
    for h in horizons:
        ic_rows, pf_rows = [], []
        for date, cross in frame.groupby("observation_date", sort=True):
            valid = cross.dropna(subset=["score", f"fwd_{h}"]).copy()
            if len(valid) < min_cs:
                continue
            ic, _ = spearmanr(valid["score"], valid[f"fwd_{h}"])
            if np.isfinite(ic):
                ic_rows.append(float(ic))
            valid = valid.sort_values(["score", "instrument_id"], ascending=[False, True])
            selected = valid.head(top_n)
            pf_rows.append({
                "date": date,
                "max_fwd_end_date": valid[f"fwd_end_{h}"].max(),
                "top_gross": float(np.expm1(selected[f"fwd_{h}"]).mean()),
                "benchmark_gross": float(np.expm1(valid[f"fwd_{h}"]).mean()),
                "random_top3_gross": random_top_n_mean(
                    np.expm1(valid[f"fwd_{h}"].to_numpy()), top_n, 250, rng
                )
            })
        mean, lo, hi, p = bootstrap_mean(ic_rows, block, reps, rng)
        cached[h] = {"ic_mean": mean, "ic_ci90_low": lo, "ic_ci90_high": hi,
                     "p_raw": p, "portfolio": pd.DataFrame(pf_rows)}
        pvals.append(p)
    padj = holm(pvals)
    output_rows = []
    for h, p_adj in zip(horizons, padj):
        item = cached[h]
        pf = select_non_overlapping_cohorts(item["portfolio"])
        if pf.empty:
            continue
        cost_pairs = [(0, 0)] + [(c, s) for c in cfg["costs"]["commission_bps_per_side"] for s in cfg["costs"]["slippage_bps_per_side"]]
        top_gross = pf["top_gross"].to_numpy()
        bench = pf["benchmark_gross"].to_numpy()
        random_top3 = pf["random_top3_gross"].to_numpy()
        gross_excess = top_gross - bench
        gross_random_excess = top_gross - random_top3
        ex_mean_gross, ex_lo_gross, ex_hi_gross, _ = bootstrap_mean(gross_excess, block, reps, rng)
        rnd_mean_gross, rnd_lo_gross, rnd_hi_gross, _ = bootstrap_mean(gross_random_excess, block, reps, rng)
        session_dates = sorted(frame["observation_date"].dropna().unique())
        session_pos = {pd.Timestamp(d): i for i, d in enumerate(session_dates)}
        selected_positions = [session_pos[pd.Timestamp(d)] for d in pf["date"] if pd.Timestamp(d) in session_pos]
        mean_spacing = float(np.mean(np.diff(selected_positions))) if len(selected_positions) > 1 else float(h)
        periods_per_year = cfg["evaluation"]["annualization"] / max(mean_spacing, 1.0)
        bm = metrics(bench, periods_per_year)
        for comm, slip in cost_pairs:
                cost = 2 * (comm + slip) / 10000
                top = top_gross - cost
                excess = gross_excess - cost
                random_excess = gross_random_excess - cost
                ex_mean = None if ex_mean_gross is None else ex_mean_gross - cost
                ex_lo = None if ex_lo_gross is None else ex_lo_gross - cost
                ex_hi = None if ex_hi_gross is None else ex_hi_gross - cost
                # Both TOP3 and random TOP3 pay identical trading costs.
                # Their relative excess is therefore invariant to the common cost.
                random_excess_mean = rnd_mean_gross
                random_excess_lo = rnd_lo_gross
                random_excess_hi = rnd_hi_gross
                tm = metrics(top, periods_per_year)
                output_rows.append({
                    "horizon": h, "commission_bps_per_side": comm,
                    "scenario": "gross_reference" if comm == 0 and slip == 0 else "net_cost_stress",
                    "slippage_bps_per_side": slip, "round_trip_cost_bps": 2 * (comm + slip),
                    "rank_ic_mean": item["ic_mean"], "rank_ic_p_raw": item["p_raw"],
                    "rank_ic_p_holm": p_adj,
                    "rank_ic_pass": bool(item["ic_mean"] is not None and item["ic_mean"] > 0 and p_adj < cfg["evaluation"]["alpha"]),
                    "excess_mean": ex_mean,
                    "excess_lower_95_one_sided": ex_lo,
                    "excess_upper_95_one_sided": ex_hi,
                    "excess_pass": bool(ex_lo is not None and ex_lo > 0),
                    "random_top3_excess_mean": random_excess_mean,
                    "random_top3_excess_lower_95_one_sided": random_excess_lo,
                    "random_top3_excess_upper_95_one_sided": random_excess_hi,
                    "portfolio_cohort_count": len(pf),
                    "mean_cohort_spacing_sessions": mean_spacing,
                    "annualization_periods_per_year": periods_per_year,
                    "top3_sharpe": tm["sharpe"], "top3_calmar": tm["calmar"],
                    "top3_cagr": tm["cagr"], "top3_mdd": tm["mdd"], "top3_volatility": tm["volatility"],
                    "benchmark_sharpe": bm["sharpe"], "benchmark_calmar": bm["calmar"],
                    "benchmark_cagr": bm["cagr"], "benchmark_mdd": bm["mdd"], "benchmark_volatility": bm["volatility"]
                })
    result = {
        "experiment_id": cfg["experiment_id"], "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "SPOT-PROXY RESEARCH ONLY; NOT FUTURES PNL OR A LIVE FUTURES SIGNAL",
        "oos_start": oos_start.date().isoformat(),
        "eligible_stock_tickers": [x["ticker"] for x in universe["eligible_tickers"]],
        "eligible_stock_ticker_count": len(universe["eligible_tickers"]),
        "cost_grid": output_rows,
        "limitations": [
            "Current ISS listing snapshot used; historical point-in-time membership not reconstructed.",
            "Spot proxy returns omit futures basis, roll, margin, multipliers and execution.",
            "Commission/slippage are deterministic stress assumptions, not measured fills.",
            "H is measured in each instrument's own observed rows, not certified common FORTS sessions.",
            "Portfolio metrics use greedily purged cohorts: the next portfolio entry is no earlier than the latest forward endpoint in the prior cross-section; annualization uses observed mean spacing between selected cohort starts."
        ]
    }
    out_json, out_csv, report = (ROOT / cfg["outputs"][k] for k in ("json", "csv", "report"))
    out_json.parent.mkdir(parents=True, exist_ok=True)
    report.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    pd.DataFrame(output_rows).to_csv(out_csv, index=False, encoding="utf-8-sig")
    lines = [
        "# H-FP-001: RS20 spot-proxy results", "",
        f"- Generated UTC: {result['generated_at_utc']}",
        f"- OOS start: {result['oos_start']}",
        f"- Eligible stock underlyings: {result['eligible_stock_ticker_count']}",
        f"- Tickers: {', '.join(result['eligible_stock_tickers'])}", "",
        "> Spot-proxy research only. Not a futures backtest, executable PnL, or live signal.", "",
        "| H | Comm/side bp | Slip/side bp | RT bp | Rank IC | Holm p | Excess vs EW | EW one-sided 95% LB | Excess vs random TOP3 | Sharpe | Calmar | CAGR | MDD | Vol |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"
    ]
    for r in output_rows:
        f = lambda x: "NA" if x is None else f"{x:.4f}"
        lines.append(f"| {r['horizon']} | {r['commission_bps_per_side']} | {r['slippage_bps_per_side']} | {r['round_trip_cost_bps']} | {f(r['rank_ic_mean'])} | {f(r['rank_ic_p_holm'])} | {f(r['excess_mean'])} | {f(r['excess_lower_95_one_sided'])} | {f(r['random_top3_excess_mean'])} | {f(r['top3_sharpe'])} | {f(r['top3_calmar'])} | {f(r['top3_cagr'])} | {f(r['top3_mdd'])} | {f(r['top3_volatility'])} |")
    lines += ["", "## Limitations", *[f"- {x}" for x in result["limitations"]], ""]
    report.write_text("\n".join(lines), encoding="utf-8")
    print("JSON:", out_json)
    print("CSV:", out_csv)
    print("Report:", report)
    print("Rows:", len(output_rows))


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--prepare-universe", action="store_true")
    group.add_argument("--run", action="store_true")
    args = parser.parse_args()
    cfg = load_cfg()
    prepare_universe(cfg) if args.prepare_universe else run(cfg)


if __name__ == "__main__":
    main()
