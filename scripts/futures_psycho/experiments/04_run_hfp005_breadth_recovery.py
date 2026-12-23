from __future__ import annotations

"""H-FP-005 Breadth-confirmed recovery: owner-run TEST + current SIGNAL.

Uses existing local pipeline outputs only. Target is IMOEX spot/index proxy,
not actual MIX futures PnL. All machine outputs stay under gitignored data/.
"""

import json
import math
import sqlite3
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
PANEL = ROOT / "data/processed/top50/top50_panel.parquet"
INDEX_DB = ROOT / "data/processed/moex_daily_adjusted.sqlite"
REPORT = ROOT / "docs/futures_psycho/HFP005_BREADTH_RECOVERY_REPORT.md"
MACHINE = ROOT / "data/futures_psycho/hfp005_breadth_recovery_results.json"

LOOKBACK = 252
QUANTILE = 0.75
MIN_VALID = 30
HORIZONS = (1, 2, 3, 4, 5)
OOS_FRACTION = 0.30
PRIMARY_COST_BPS = 20.0
COST_GRID_BPS = (10.0, 20.0, 30.0, 50.0)
BOOT_REPS = 10_000
BLOCK = 5
SEED = 20261223
ALPHA = 0.05
ISS_URL = "https://iss.moex.com/iss/engines/futures/markets/forts/securities.json?iss.meta=off"


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    tmp.replace(path)


def load_panel():
    if not PANEL.exists():
        raise FileNotFoundError(f"Existing PIT TOP50 panel not found: {PANEL}")
    x = pd.read_parquet(PANEL)
    required = {"tradedate", "secid", "adjusted_close", "bar_available"}
    if not required.issubset(x.columns):
        raise ValueError(f"TOP50 panel missing columns: {sorted(required-set(x.columns))}")
    x = x.loc[x["bar_available"].eq(1)].copy()
    x["tradedate"] = pd.to_datetime(x["tradedate"], errors="coerce").dt.normalize()
    x["secid"] = x["secid"].astype(str).str.upper()
    x["adjusted_close"] = pd.to_numeric(x["adjusted_close"], errors="coerce")
    x = x.dropna(subset=["tradedate", "secid", "adjusted_close"])
    x = x.loc[x["adjusted_close"].gt(0)].sort_values(["secid", "tradedate"])
    if x.duplicated(["tradedate", "secid"]).any():
        raise ValueError("Duplicate date/ticker rows in PIT TOP50 panel.")
    if x.empty:
        raise ValueError("PIT TOP50 panel has no usable rows.")
    meta = {
        "path": str(PANEL.relative_to(ROOT)), "rows": int(len(x)),
        "tickers": int(x.secid.nunique()), "sessions": int(x.tradedate.nunique()),
        "from": x.tradedate.min().date().isoformat(),
        "through": x.tradedate.max().date().isoformat(),
    }
    return x.reset_index(drop=True), meta


def load_index():
    if not INDEX_DB.exists():
        raise FileNotFoundError(f"Existing adjusted MOEX database not found: {INDEX_DB}")
    con = sqlite3.connect(INDEX_DB.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        con.execute("PRAGMA query_only=ON")
        rows = con.execute("""
            SELECT UPPER(secid), tradedate, adjusted_close
            FROM adjusted_daily_bars
            WHERE UPPER(secid) IN ('IMOEX','IMOEX2')
            ORDER BY tradedate, secid
        """).fetchall()
    finally:
        con.close()
    if not rows:
        raise ValueError("No IMOEX/IMOEX2 series in adjusted_daily_bars; no substitute will be fabricated.")
    x = pd.DataFrame(rows, columns=["secid", "tradedate", "adjusted_close"])
    x["tradedate"] = pd.to_datetime(x.tradedate, errors="coerce").dt.normalize()
    x["adjusted_close"] = pd.to_numeric(x.adjusted_close, errors="coerce")
    x = x.dropna(subset=["tradedate", "adjusted_close"])
    x = x.loc[x.adjusted_close.gt(0)].copy()
    x["priority"] = x.secid.map({"IMOEX": 0, "IMOEX2": 1}).fillna(9)
    x = x.sort_values(["tradedate", "priority"]).drop_duplicates("tradedate")
    x = x.sort_values("tradedate").reset_index(drop=True)
    if len(x) < 300:
        raise ValueError(f"IMOEX proxy history too short: {len(x)} rows.")
    meta = {
        "path": str(INDEX_DB.relative_to(ROOT)), "table": "adjusted_daily_bars",
        "series": sorted(x.secid.unique().tolist()), "rows": int(len(x)),
        "from": x.tradedate.min().date().isoformat(),
        "through": x.tradedate.max().date().isoformat(),
        "boundary": "IMOEX adjusted index proxy; not MIX futures returns.",
    }
    return x[["tradedate", "adjusted_close"]], meta


def breadth_panel(panel):
    dates = pd.DatetimeIndex(sorted(panel.tradedate.unique()))
    prev_session = pd.Series(dates[:-1].values, index=dates[1:])
    x = panel.copy()
    g = x.groupby("secid", sort=False)
    x["prev_close"] = g.adjusted_close.shift(1)
    x["prev_date"] = g.tradedate.shift(1)
    x["expected_prev_date"] = x.tradedate.map(prev_session)
    x["valid"] = x.prev_close.notna() & x.prev_date.eq(x.expected_prev_date) & x.prev_close.gt(0)
    x["ret"] = x.adjusted_close / x.prev_close - 1.0
    x["adv"] = x.valid & x.ret.gt(0)
    x["dec"] = x.valid & x.ret.lt(0)
    x["flat"] = x.valid & x.ret.eq(0)
    d = x.groupby("tradedate", sort=True).agg(
        pit_universe=("secid", "nunique"), valid=("valid", "sum"),
        advancers=("adv", "sum"), decliners=("dec", "sum"), unchanged=("flat", "sum")
    )
    directional = d.advancers + d.decliners
    d["breadth"] = d.advancers / directional.replace(0, np.nan)
    d.loc[d.valid.lt(MIN_VALID), "breadth"] = np.nan
    d["threshold"] = d.breadth.shift(1).rolling(LOOKBACK, min_periods=LOOKBACK).quantile(QUANTILE)
    d["above"] = d.breadth.gt(d.threshold) & d.breadth.notna() & d.threshold.notna()
    d["trigger"] = d.above & d.above.shift(1).fillna(False)
    d.index.name = "tradedate"
    return d.reset_index()


def block_stat(values, rng):
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < max(20, 2 * BLOCK):
        return {"n": n, "mean": float(x.mean()) if n else None,
                "lower": None, "p": None, "status": "INSUFFICIENT_SAMPLE"}
    nblocks = math.ceil(n / BLOCK)
    starts = rng.integers(0, n, size=(BOOT_REPS, nblocks))
    idx = ((starts[:, :, None] + np.arange(BLOCK)[None, None, :]) % n)
    idx = idx.reshape(BOOT_REPS, -1)[:, :n]
    samples = x[idx].mean(axis=1)
    null = (x - x.mean())[idx].mean(axis=1)
    return {
        "n": n, "mean": float(x.mean()),
        "lower": float(np.quantile(samples, 0.05)),
        "p": float((1 + np.count_nonzero(null >= x.mean())) / (BOOT_REPS + 1)),
        "status": "OK",
    }


def holm(values):
    p = [1.0 if v is None or not np.isfinite(v) else float(v) for v in values]
    order = sorted(range(len(p)), key=lambda i: p[i])
    out, running = [1.0] * len(p), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p)-rank) * p[i]))
        out[i] = running
    return out


def events_and_test(breadth, index):
    m = breadth.merge(index, on="tradedate", how="inner", validate="one_to_one")
    m = m.sort_values("tradedate").reset_index(drop=True)
    events = []
    last_entry = None
    for pos in np.flatnonzero(m.trigger.fillna(False).to_numpy()):
        entry = int(pos) + 1
        if entry >= len(m):
            continue
        if last_entry is not None and entry <= last_entry + max(HORIZONS):
            continue
        row = {
            "trigger_date": m.iloc[pos].tradedate,
            "entry_date": m.iloc[entry].tradedate,
            "breadth": float(m.iloc[pos].breadth),
            "threshold": float(m.iloc[pos].threshold),
            "valid_constituents": int(m.iloc[pos].valid),
        }
        complete = True
        p0 = float(m.iloc[entry].adjusted_close)
        for h in HORIZONS:
            end = entry + h
            if end >= len(m):
                complete = False
                break
            row[f"gross_h{h}"] = float(m.iloc[end].adjusted_close / p0 - 1.0)
        if complete:
            events.append(row)
            last_entry = entry
    e = pd.DataFrame(events)
    split = min(int(len(m) * (1-OOS_FRACTION)), len(m)-1)
    oos_start = m.iloc[split].tradedate
    oos = e.loc[e.entry_date.ge(oos_start)].copy() if len(e) else e
    rng = np.random.default_rng(SEED)
    raw_p, detail = [], {}
    for h in HORIZONS:
        gross = oos[f"gross_h{h}"].to_numpy(float) if len(oos) else np.array([])
        net = gross - PRIMARY_COST_BPS / 10000.0
        base = m.loc[m.tradedate.ge(oos_start), ["tradedate", "adjusted_close"]].copy()
        base[f"fwd{h}"] = base.adjusted_close.shift(-h) / base.adjusted_close - 1.0
        unconditional = base[f"fwd{h}"].dropna().to_numpy(float)
        benchmark_mean = float(unconditional.mean()) if len(unconditional) else np.nan
        net_stat = block_stat(net, rng)
        excess = net - benchmark_mean
        excess_stat = block_stat(excess, rng)
        detail[f"H{h}"] = {
            "events": int(len(net)),
            "gross_mean": float(gross.mean()) if len(gross) else None,
            "net_mean": float(net.mean()) if len(net) else None,
            "net_lower_95_one_sided": net_stat["lower"],
            "net_p": net_stat["p"],
            "net_status": net_stat["status"],
            "unconditional_gross_mean": benchmark_mean if np.isfinite(benchmark_mean) else None,
            "net_excess_vs_unconditional": float(excess.mean()) if len(excess) else None,
            "excess_lower_95_one_sided": excess_stat["lower"],
            "excess_p": excess_stat["p"],
            "excess_status": excess_stat["status"],
            "cost_sensitivity_net_mean": {
                str(int(c)): float(np.mean(gross - c/10000.0)) if len(gross) else None
                for c in COST_GRID_BPS
            },
        }
        raw_p.extend([net_stat["p"], excess_stat["p"]])
    adj = holm(raw_p)
    for i, h in enumerate(HORIZONS):
        detail[f"H{h}"]["net_holm_p"] = adj[2*i]
        detail[f"H{h}"]["excess_holm_p"] = adj[2*i+1]
    survive = True
    for h in HORIZONS:
        d = detail[f"H{h}"]
        checks = (
            d["net_mean"] is not None and d["net_mean"] > 0,
            d["net_lower_95_one_sided"] is not None and d["net_lower_95_one_sided"] > 0,
            d["net_holm_p"] <= ALPHA,
            d["net_excess_vs_unconditional"] is not None and d["net_excess_vs_unconditional"] > 0,
            d["excess_lower_95_one_sided"] is not None and d["excess_lower_95_one_sided"] > 0,
            d["excess_holm_p"] <= ALPHA,
        )
        survive = survive and all(checks)
    return m, {
        "status": "SURVIVED" if survive else "KILLED_OR_INSUFFICIENT",
        "oos_start": oos_start.date().isoformat(),
        "oos_sessions": int(m.tradedate.ge(oos_start).sum()),
        "oos_events": int(len(oos)),
        "primary_cost_bps_round_trip": PRIMARY_COST_BPS,
        "bootstrap_reps": BOOT_REPS, "block_length": BLOCK,
        "holm_family_size": 10, "horizons": detail,
        "trigger_count": int(m.trigger.sum()),
        "non_overlapping_events_full_sample": int(len(e)),
    }


def fetch_mix_contracts():
    try:
        out, start, limit = [], 0, 1000
        while True:
            url = ISS_URL + f"&limit={limit}&start={start}"
            req = urllib.request.Request(url, headers={"User-Agent": "FuturesPsychoResearch/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                payload = json.loads(r.read().decode("utf-8"))
            block = payload.get("securities", {})
            cols, rows = block.get("columns", []), block.get("data", [])
            if not cols:
                raise ValueError("MOEX ISS securities response has no columns.")
            for values in rows:
                row = dict(zip(cols, values))
                if str(row.get("ASSETCODE", "")).upper() == "MIX":
                    out.append({k: row.get(k) for k in (
                        "SECID", "SHORTNAME", "LASTTRADEDATE", "SETTLEDATE", "STATUS"
                    )})
            if len(rows) < limit:
                break
            start += len(rows)
        return out, None
    except Exception as exc:
        return [], f"{type(exc).__name__}: {exc}"


def main():
    result = {"generated_at_utc": datetime.now(timezone.utc).isoformat(), "status": "BLOCKED"}
    try:
        panel, pmeta = load_panel()
        index, imeta = load_index()
        breadth = breadth_panel(panel)
        merged, test = events_and_test(breadth, index)
        contracts, iss_error = fetch_mix_contracts()
        latest = breadth.iloc[-1]
        result.update({
            "status": test["status"], "panel": pmeta, "index_proxy": imeta,
            "breadth_sessions": int(len(breadth)),
            "valid_breadth_sessions": int(breadth.breadth.notna().sum()),
            "trigger_sessions": int(breadth.trigger.sum()),
            "test": test,
            "current_signal": {
                "as_of_date": latest.tradedate.date().isoformat(),
                "breadth": None if pd.isna(latest.breadth) else float(latest.breadth),
                "threshold_75pct": None if pd.isna(latest.threshold) else float(latest.threshold),
                "valid_constituents": int(latest.valid),
                "advancers": int(latest.advancers), "decliners": int(latest.decliners),
                "trigger": bool(latest.trigger),
                "candidate_mix_contracts_from_iss": contracts,
                "iss_error": iss_error,
                "execution_status": "BLOCKED_PROXY_ONLY_NO_VERIFIED_FUTURES_QUOTE_MARGIN_OR_LIQUIDITY",
            },
            "decision": (
                "Proxy hypothesis survived. This is not an executable MIX futures signal; "
                "actual futures validation and Portfolio Agent review remain mandatory."
                if test["status"] == "SURVIVED"
                else "H-FP-005 did not pass all frozen OOS economic gates. No signal and no trade."
            ),
        })
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["decision"] = "TEST/SIGNAL blocked by missing local input or failed invariant. No proxy substitution, no signal and no trade."

    lines = [
        "# H-FP-005 — Breadth-confirmed recovery", "",
        f"- Generated UTC: {result['generated_at_utc']}",
        f"- Verdict: **{result['status']}**", "",
        "## Frozen specification",
        "- PIT TOP50 membership by prior 60-session turnover.",
        "- Breadth = advancers / (advancers + decliners); unchanged constituents excluded.",
        f"- Minimum valid constituents: 30; missing/non-consecutive returns excluded, never forward-filled.",
        "- Trigger: breadth above its trailing 252-valid-session 75th percentile on two consecutive sessions.",
        "- Threshold is shifted one session and excludes the evaluated date.",
        "- Entry: next common IMOEX session close after confirmation; H1–H5 measured from entry close.",
        "- Five-session cooldown prevents overlapping H5 cohorts.",
        "- OOS: final 30% of common sessions; primary round-trip cost 20 bps; sensitivity 10/20/30/50 bps.",
        "- Moving-block bootstrap: 10,000 replicates, block length 5; Holm FWER 5% over 10 comparisons.",
        "- Survival requires positive net return and lower 95% bound, plus positive excess over unconditional index holding with lower bound >0 and Holm p <= 0.05 at every horizon.",
        "", "## Data sources",
    ]
    for key in ("panel", "index_proxy"):
        if result.get(key):
            lines.append(f"### {key}")
            lines.extend(f"- {k}: {v}" for k, v in result[key].items())
    lines += ["", "## Test results"]
    if result.get("test", {}).get("horizons"):
        lines += [
            "| Horizon | Events | Gross mean | Net mean | Net L95 | Net Holm p | Unconditional mean | Excess mean | Excess L95 | Excess Holm p |",
            "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for h, d in result["test"]["horizons"].items():
            f = lambda v: "NA" if v is None else f"{v:.6f}"
            lines.append(
                f"| {h} | {d['events']} | {f(d['gross_mean'])} | {f(d['net_mean'])} | "
                f"{f(d['net_lower_95_one_sided'])} | {f(d['net_holm_p'])} | "
                f"{f(d['unconditional_gross_mean'])} | {f(d['net_excess_vs_unconditional'])} | "
                f"{f(d['excess_lower_95_one_sided'])} | {f(d['excess_holm_p'])} |"
            )
        lines += ["", "### Net mean cost sensitivity"]
        for h, d in result["test"]["horizons"].items():
            lines.append(f"- {h}: " + ", ".join(f"{c} bps={v:.6f}" for c, v in d["cost_sensitivity_net_mean"].items()))
    elif result.get("error"):
        lines.append(f"- Blocked: {result['error']}")
    else:
        lines.append("- No test output.")
    lines += ["", "## Current signal"]
    if result.get("current_signal"):
        lines.extend(f"- {k}: {v}" for k, v in result["current_signal"].items())
    else:
        lines.append("- Unavailable.")
    lines += [
        "", "## Interpretation boundary",
        "- Target is IMOEX adjusted index, not actual MIX futures returns. This is transfer research only.",
        "- ISS contract identifiers do not verify current quote, spread, liquidity, margin or executable price.",
        "- Survival cannot authorize a trade; actual MIX futures validation and Portfolio Agent review remain required.",
        "- Killed/insufficient results cannot be rescued by post-result parameter changes.",
        "", "## Reproducibility",
        "- Inputs are existing local outputs; no manual file upload is required.",
        "- Machine-readable JSON is local and gitignored: data/futures_psycho/hfp005_breadth_recovery_results.json",
        "- Script: scripts/futures_psycho/experiments/04_run_hfp005_breadth_recovery.py", "",
    ]
    atomic_write(MACHINE, json.dumps(result, ensure_ascii=False, indent=2, default=str) + "\n")
    atomic_write(REPORT, "\n".join(lines))
    print(f"Status: {result['status']}")
    if result.get("error"):
        print(result["error"], file=sys.stderr)
    print(f"Report: {REPORT.relative_to(ROOT)}")
    print(f"Machine output (local/gitignored): {MACHINE.relative_to(ROOT)}")
    if result.get("current_signal"):
        s = result["current_signal"]
        print(f"Signal date: {s['as_of_date']} | trigger={s['trigger']} | breadth={s['breadth']} | threshold={s['threshold_75pct']}")
        print(f"Execution: {s['execution_status']}")
    return 1 if result["status"] == "BLOCKED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
