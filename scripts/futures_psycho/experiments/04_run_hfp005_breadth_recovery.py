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
    # Use the existing raw Global Macro source so the latest refreshed session
    # is available; apply the daily-bar validity policy used by process_dataset.py.
    raw_db = ROOT / "data/gm_dataset/global_macro.sqlite"
    if not raw_db.exists():
        raise FileNotFoundError(f"Existing raw Global Macro database not found: {raw_db}")
    con = sqlite3.connect(raw_db.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        con.execute("PRAGMA query_only=ON")
        rows = con.execute("""
            SELECT candle_time, open, high, low, close, is_partial
            FROM candles
            WHERE instrument_id='IMOEX' AND timeframe='1d'
            ORDER BY candle_time
        """).fetchall()
    finally:
        con.close()
    if not rows:
        raise ValueError("No daily IMOEX rows in the existing Global Macro source.")
    raw = pd.DataFrame(rows, columns=["candle_time", "open", "high", "low", "close", "is_partial"])
    raw["tradedate"] = pd.to_datetime(raw.candle_time, errors="coerce").dt.normalize()
    for col in ("open", "high", "low", "close"):
        raw[col] = pd.to_numeric(raw[col], errors="coerce")
    raw["is_partial"] = raw["is_partial"].fillna(0).astype(bool)
    raw = raw.dropna(subset=["tradedate"]).sort_values("tradedate")
    if raw.tradedate.duplicated().any():
        raise ValueError("Duplicate daily IMOEX source dates.")
    working_saturdays = {
        "2016-02-20", "2018-04-28", "2018-06-09", "2018-12-29",
        "2021-02-20", "2024-04-27", "2024-11-02", "2024-12-28", "2025-11-01",
    }
    segment, records = 0, []
    for row in raw.itertuples(index=False):
        day = row.tradedate.date().isoformat()
        weekend_excluded = row.tradedate.weekday() >= 5 and day not in working_saturdays
        valid_ohlc = (
            pd.notna(row.open) and pd.notna(row.high) and pd.notna(row.low)
            and pd.notna(row.close) and row.close > 0
            and row.high >= max(row.open, row.close, row.low)
            and row.low <= min(row.open, row.close, row.high)
        )
        if row.is_partial or weekend_excluded or not valid_ohlc:
            segment += 1
            continue
        records.append({
            "tradedate": row.tradedate,
            "adjusted_close": float(row.close),
            "continuity_segment": segment,
        })
    x = pd.DataFrame(records)
    if len(x) < 300:
        raise ValueError(f"Usable IMOEX daily proxy history too short: {len(x)} rows.")
    meta = {
        "path": str(raw_db.relative_to(ROOT)), "table": "candles",
        "instrument_id": "IMOEX", "timeframe": "1d",
        "rows": int(len(x)), "continuity_segments": int(x.continuity_segment.nunique()),
        "from": x.tradedate.min().date().isoformat(),
        "through": x.tradedate.max().date().isoformat(),
        "boundary": "Raw daily IMOEX index close after approved OHLC/partial/weekend filters; not MIX futures returns.",
    }
    return x, meta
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
            if end >= len(m) or m.iloc[end].continuity_segment != m.iloc[entry].continuity_segment:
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
        base = m.loc[m.tradedate.ge(oos_start), ["tradedate", "adjusted_close", "continuity_segment"]].copy()
        base[f"fwd{h}"] = base.adjusted_close.shift(-h) / base.adjusted_close - 1.0
        base[f"fwd{h}_segment"] = base.continuity_segment.shift(-h)
        base.loc[base.continuity_segment.ne(base[f"fwd{h}_segment"]), f"fwd{h}"] = np.nan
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
    sufficient = True
    for h in HORIZONS:
        d = detail[f"H{h}"]
        sufficient = sufficient and d["net_status"] == "OK" and d["excess_status"] == "OK"
        checks = (
            d["net_mean"] is not None and d["net_mean"] > 0,
            d["net_lower_95_one_sided"] is not None and d["net_lower_95_one_sided"] > 0,
            d["net_holm_p"] <= ALPHA,
            d["net_excess_vs_unconditional"] is not None and d["net_excess_vs_unconditional"] > 0,
            d["excess_lower_95_one_sided"] is not None and d["excess_lower_95_one_sided"] > 0,
            d["excess_holm_p"] <= ALPHA,
        )
        survive = survive and all(checks)
    verdict = "INSUFFICIENT" if not sufficient else ("SURVIVED" if survive else "KILLED")
    return m, {
        "status": verdict,
        "oos_start": oos_start.date().isoformat(),
        "oos_sessions": int(m.tradedate.ge(oos_start).sum()),
        "oos_events": int(len(oos)),
        "primary_cost_bps_round_trip": PRIMARY_COST_BPS,
        "bootstrap_reps": BOOT_REPS, "block_length": BLOCK,
        "holm_family_size": 10, "horizons": detail,
        "trigger_count": int(m.trigger.sum()),
        "non_overlapping_events_full_sample": int(len(e)),
        "oos_event_rows": [
            {
                "trigger_date": r["trigger_date"].date().isoformat(),
                "entry_date": r["entry_date"].date().isoformat(),
                "breadth": float(r["breadth"]),
                "threshold": float(r["threshold"]),
                "valid_constituents": int(r["valid_constituents"]),
                **{f"H{h}": float(r[f"gross_h{h}"]) for h in HORIZONS},
            }
            for r in oos.to_dict(orient="records")
        ],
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
                "entry_rule": "If the hypothesis survives and the two-session trigger is present, proxy entry is the next common IMOEX session close.",
                "invalidation": "No entry if breadth is at/below its trailing threshold, fewer than 30 constituents have valid consecutive-session returns, or the two-consecutive-session condition is absent; an unentered trigger expires after the next session.",
                "candidate_mix_contracts_from_iss": contracts,
                "iss_error": iss_error,
                "research_signal_state": (
                    "NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED"
                    if test["status"] != "SURVIVED"
                    else ("PROXY_TRIGGER_PRESENT_NOT_EXECUTABLE" if bool(latest.trigger) else "NO_CURRENT_PROXY_TRIGGER")
                ),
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
        "## Decision",
        result.get("decision", "No decision text."),
        "",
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
    lines += [
        "",
        "## Breadth diagnostics",
        f"- Breadth sessions: {result.get('breadth_sessions', 'NA')}",
        f"- Valid breadth sessions: {result.get('valid_breadth_sessions', 'NA')}",
        f"- Trigger sessions: {result.get('trigger_sessions', 'NA')}",
        "",
        "## Test results",
    ]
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
        lines += ["", "### OOS event observations", "",
                   "| Trigger date | Entry date | Breadth | Threshold | Valid names | H1 | H2 | H3 | H4 | H5 |",
                   "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for r in result["test"].get("oos_event_rows", []):
            lines.append(
                f"| {r['trigger_date']} | {r['entry_date']} | {r['breadth']:.4f} | "
                f"{r['threshold']:.4f} | {r['valid_constituents']} | " +
                " | ".join("{:.6f}".format(r["H" + str(h)]) for h in HORIZONS) + " |"
            )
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
        "- Target is the filtered raw daily IMOEX index close, not actual MIX futures returns. This is transfer research only.",
        "- The frozen trigger does not require a prior drawdown filter; it tests persistent broad participation, not a separately conditioned post-selloff rebound.",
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
