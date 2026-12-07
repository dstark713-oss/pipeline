from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PANEL = ROOT / "data" / "processed" / "top50" / "top50_panel.parquet"
SIGNAL_REPORT = ROOT / "docs" / "tools" / "rs_ru_stocks" / "latest.md"
OUT_MD = ROOT / "docs" / "portfolio" / "latest.md"
OUT_JSON = ROOT / "data" / "output" / "portfolio_review" / "latest.json"
FUNDAMENTAL = ROOT / "docs" / "global_macro_research" / "05_equity_valuation_selected_seven.md"
WATCHLIST = ["T", "SBER", "YDEX", "BAZA", "OZPH", "LKOH", "TATN"]
WEIGHTS = {"SBER": 0.05, "SBLB": 0.05, "SBMM": 0.90}


def load_panel() -> pd.DataFrame:
    if not PANEL.exists():
        raise FileNotFoundError(f"PIT panel missing: {PANEL}")
    df = pd.read_parquet(PANEL)
    required = {"tradedate", "secid", "adjusted_close"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"PIT panel missing columns: {sorted(missing)}")
    df = df[list(required)].copy()
    df["tradedate"] = pd.to_datetime(df["tradedate"], errors="coerce")
    df["secid"] = df["secid"].astype(str).str.upper()
    df["adjusted_close"] = pd.to_numeric(df["adjusted_close"], errors="coerce")
    df = df.dropna().sort_values(["tradedate", "secid"])
    if df.duplicated(["tradedate", "secid"]).any():
        raise ValueError("PIT panel has duplicate date/SECID keys.")
    return df


def read_current_ranks() -> dict[str, dict[str, int]]:
    ranks: dict[str, dict[str, int]] = {"RS 240/60": {}, "Ridge H20": {}}
    if not SIGNAL_REPORT.exists():
        return ranks
    text = SIGNAL_REPORT.read_text(encoding="utf-8")
    sections = [("RS 240/60 TOP10", "RS 240/60"), ("Ridge Target B / H20 TOP10", "Ridge H20")]
    for heading, key in sections:
        part = text.split("## " + heading, 1)
        if len(part) < 2:
            continue
        block = part[1].split("\n## ", 1)[0]
        for m in re.finditer(r"\|\s*(\d+)\s*\|\s*([A-Z0-9]+)\s*\|", block):
            ranks[key][m.group(2)] = int(m.group(1))
    return ranks


def summarize(x: pd.Series) -> dict:
    x = pd.to_numeric(x, errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
    if x.empty:
        return {"n": 0}
    return {
        "n": int(len(x)),
        "mean": float(x.mean()),
        "median": float(x.median()),
        "positive_share": float((x > 0).mean()),
    }


def backtest_rs(panel: pd.DataFrame) -> dict:
    # Historical point-in-time cross-sectional test: rank by t-240 -> t-60
    # momentum, then compare forward H20 return. No current-universe survivorship.
    px = panel.pivot(index="tradedate", columns="secid", values="adjusted_close").sort_index()
    px = px.where(px > 0)
    dates = px.index
    if len(dates) < 280:
        raise ValueError(f"Only {len(dates)} panel sessions; need at least 280.")
    formation = px.shift(60) / px.shift(240) - 1.0
    forward20 = px.shift(-20) / px - 1.0
    top_lifts, bottom_lifts, spreads, top_returns, cohort_returns = [], [], [], [], []
    records = []
    for i in range(240, len(dates) - 20):
        f = formation.iloc[i]
        y = forward20.iloc[i]
        cohort = f.index[f.notna() & y.notna()]
        if len(cohort) < 30:
            continue
        f, y = f.loc[cohort], y.loc[cohort]
        # deterministic tie-break on SECID; only the formation-date cohort is eligible.
        ranked = f.sort_values(ascending=False, kind="mergesort")
        top = ranked.index[:10]
        bottom = ranked.index[-10:]
        top_mean = float(y.reindex(top).mean())
        cohort_mean = float(y.mean())
        bottom_mean = float(y.reindex(bottom).mean())
        top_lifts.append(top_mean - cohort_mean)
        bottom_lifts.append(bottom_mean - cohort_mean)
        spreads.append(top_mean - bottom_mean)
        top_returns.append(top_mean)
        cohort_returns.append(cohort_mean)
        records.append({
            "date": str(dates[i].date()), "cohort_n": int(len(cohort)),
            "top10_h20": top_mean, "cohort_equal_h20": cohort_mean,
            "top10_lift": top_mean - cohort_mean, "top10_bottom10_spread": top_mean-bottom_mean
        })
    return {
        "formation_dates": len(records),
        "first_date": records[0]["date"] if records else None,
        "last_date": records[-1]["date"] if records else None,
        "top10_h20": summarize(pd.Series(top_returns)),
        "pit_cohort_h20": summarize(pd.Series(cohort_returns)),
        "top10_lift": summarize(pd.Series(top_lifts)),
        "top10_bottom10_spread": summarize(pd.Series(spreads)),
        "records": records,
        "interpretation": "Descriptive overlapping 20-session outcomes; not independent observations, no transaction costs, no portfolio sizing. PIT formation cohort prevents using today's universe historically, but adjusted-price survivorship/delist handling and execution realism still require audit."
    }


def current_snapshot(panel: pd.DataFrame, ranks: dict) -> dict:
    px = panel.pivot(index="tradedate", columns="secid", values="adjusted_close").sort_index()
    px = px.where(px > 0)
    date = px.index[-1]
    result = {"as_of": str(date.date()), "tickers": {}}
    for ticker in sorted(set(WATCHLIST) | set(ranks["RS 240/60"]) | set(ranks["Ridge H20"])):
        if ticker not in px.columns:
            continue
        s = px[ticker].dropna()
        if len(s) < 121:
            continue
        latest = float(s.iloc[-1])
        perf = {}
        for n in (20, 60, 120):
            perf[str(n)] = float(latest / s.iloc[-n-1] - 1) if len(s) > n else None
        result["tickers"][ticker] = {
            "last_date": str(s.index[-1].date()), "trailing_return": perf,
            "rs_rank": ranks["RS 240/60"].get(ticker),
            "ridge_rank": ranks["Ridge H20"].get(ticker),
            "fundamental_shortlist": ticker in WATCHLIST
        }
    return result


def render(bt: dict, snap: dict, ranks: dict) -> str:
    lines = [
        "# Portfolio review — reproducible first-pass diagnostics",
        "",
        f"- Generated locally from existing repository data. PIT latest date: **{snap['as_of']}**.",
        "- Ridge model/training/monitoring is intentionally not modified in this work item.",
        "- This report is an evidence pack, not a transaction instruction. Actual holdings, futures, margin and cash flows must be confirmed by user.",
        "",
        "## Portfolio starting point (last user-confirmed; not reconfirmed)",
        "",
        "| Instrument | Weight | Portfolio role |",
        "|---|---:|---|",
        "| SBER | 5% | Russian bank equity; credit/ROE/country risk |",
        "| SBLB | 5% | Long-duration OFZ exposure; rates/term-premium/fiscal risk |",
        "| SBMM | ~90% | Liquid carry/opportunity-cost reserve and reported collateral |",
        "",
        "The decision problem is whether marginal capital should stay liquid, add to existing exposures, or rotate into a better risk-adjusted candidate. No fixed invested quota.",
        "",
        "## Minimal hypothesis test H1 — PIT RS 240/60 has useful H20 cross-sectional information",
        "",
        f"- Formation dates: {bt['formation_dates']} ({bt['first_date']} to {bt['last_date']}).",
        "- Selection at each historical date: top 10 from that date's available cohort, ranked by adjusted-price return from t-240 to t-60; forward outcome is t to t+20.",
        f"- Top10 mean H20: {fmt(bt['top10_h20'])}; PIT cohort equal-weight mean H20: {fmt(bt['pit_cohort_h20'])}.",
        f"- Top10 minus cohort mean: {fmt(bt['top10_lift'])}.",
        f"- Top10 minus bottom10 spread: {fmt(bt['top10_bottom10_spread'])}.",
        "",
        "Interpretation: overlapping forward windows mean observations are dependent. Treat mean/median/hit-rate as descriptive; do not infer statistical significance or expected portfolio return. No fees, liquidity constraints, execution delay, concentration caps or SBMM carry included. This is a cheap hypothesis screen, not proof of an investable strategy.",
        "",
        "## Current shortlist and quant cross-reference",
        "",
        "| SECID | Fundamental shortlist | RS rank | Ridge rank | 20-session trailing | 60-session trailing | 120-session trailing |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for ticker, v in snap["tickers"].items():
        tr=v["trailing_return"]
        lines.append(f"| {ticker} | {'yes' if v['fundamental_shortlist'] else 'no'} | {v['rs_rank'] or '—'} | {v['ridge_rank'] or '—'} | {fmt_pct(tr['20'])} | {fmt_pct(tr['60'])} | {fmt_pct(tr['120'])} |")
    lines += [
        "",
        "Ranks are nomination signals only. The fundamental shortlist was assembled previously and is not a point-in-time historical universe; retrospective performance of these names would be selection-biased. No current candidate is auto-promoted to a buy.",
        "",
        "## Portfolio-linked hypotheses and decision gates",
        "",
        "### H2 — SBER: sustainable ROE supports valuation discount narrowing",
        "- Existing evidence in the committed valuation memo: 9M26 IFRS net profit RUB 1.5299tn, ROE 24.0%, H20.0 capital ratio 13.7% after RUB 850.2bn Q3 distribution; provider P/B range 0.68–0.76x (dated 1 Dec snapshots).",
        "- Bridge to complete: normalized ROE after credit-cycle adjustment → CoE decomposition (risk-free/sovereign, equity risk, beta/structural risks) → sustainable growth from retention × ROE → justified P/B/residual-income sensitivity → implied market ROE and margin of safety.",
        "- Portfolio consequence: adding SBER increases single-bank and Russian equity beta; compare incremental expected return against SBMM and correlated futures exposure, not against an isolated share-price target.",
        "- Current script computes market-data horizons and quant ranks but does not fabricate a CoE or fair value. Valuation input reconciliation is a required next calculation.",
        "",
        "### H3 — SBLB: original duration thesis remains live but unverified",
        "- Thesis recorded at purchase: reinvestment-risk hedge and potential capital gain if market yields decline more than priced; total return must beat SBMM after costs/tax.",
        "- Available stock-equity panel contains no reliable SBLB total-return series or synchronized OFZ curve history. Therefore no defensible code test of carry/roll-down/duration attribution can be run from this dataset.",
        "- Decision gate: obtain SBLB adjusted total-return history + benchmark/holdings/duration and OFZ curve vintage; decompose carry, roll-down and yield-change contribution; compare expected forward total return with SBMM and downside under term-premium shock. Do not cut merely because today's bond price is weak, nor add based on the rate-cut narrative.",
        "",
        "### H4 — candidate rotation is portfolio-relative, not momentum chasing",
        "- The RS backtest is a nomination check. Before rotating from SBMM or adding a candidate, combine quant evidence with the prior seven-name valuation/scenario/catalyst work, normalized FCF/ROE, valuation, liquidity, factor overlap and stress loss.",
        "- Existing evidence does not yet justify a mechanical 5% allocation to any quant leader. This is a research queue, not a rebalance instruction.",
        "",
        "## Corrected interim portfolio stance",
        "",
        "**No immediate weight change pending this evidence pack's user-run data validation and valuation completion.** This is not a reaffirmed strategic no-trade: the previous decision was under-researched. Keep the last confirmed weights only as a temporary operational state; SBLB and SBER theses are now explicitly reopened for comparison with marginal SBMM capital.",
        "",
        "### What would change the allocation",
        "- SBER add: bridge shows attractive risk-adjusted expected return vs SBMM, and stress/margin/overlap checks pass.",
        "- SBER reduce: normalized ROE/credit/capital outlook materially worsens or valuation no longer compensates risk; not a one-day drawdown.",
        "- SBLB add: forward curve/total-return decomposition supports positive expected excess over SBMM with acceptable term-premium downside.",
        "- SBLB reduce: thesis invalidation (persistent inflation/fiscal/term-premium repricing or ETF structure/cost issue), not price weakness alone.",
        "- Rotate SBMM into another name only after the candidate's fundamental valuation and whole-portfolio marginal risk dominate liquidity/collateral value.",
        "",
        "## Limitations and next pass",
        "",
        "- Historical panel adjusted prices are used as available; corporate-action, delisting, stale-price and tradability treatment needs an explicit audit before interpreting H1 as a strategy result.",
        "- No futures positions, broker margin, current holdings/NAV, flows or free collateral are read or inferred.",
        "- Macro regime anchor from approved research: Russia stagnation with elevated recession risk; not an established recession. Fiscal deficit, high policy rate and weak civilian private activity weigh on broad risk-taking, but sector/company dispersion remains material.",
        "- Next PM pass after user executes: validate H1 output, finish SBER ROE–CoE–Growth bridge, obtain bond curve/SBLB data, then compare marginal 5% alternatives and submit second-pass allocation decision.",
        "",
    ]
    return "\n".join(lines)


def fmt(v: dict) -> str:
    if not v or not v.get("n"):
        return "n/a"
    return f"mean {v['mean']:+.3%}; median {v['median']:+.3%}; positive {v['positive_share']:.1%} (n={v['n']})"


def fmt_pct(v) -> str:
    return "—" if v is None or not np.isfinite(v) else f"{v:+.2%}"


def main() -> int:
    panel = load_panel()
    ranks = read_current_ranks()
    bt = backtest_rs(panel)
    snap = current_snapshot(panel, ranks)
    report = render(bt, snap, ranks)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(report, encoding="utf-8")
    payload = {"generated": pd.Timestamp.utcnow().isoformat(), "hypothesis_h1": {k:v for k,v in bt.items() if k != "records"}, "snapshot": snap, "ranks": ranks, "records": bt["records"]}
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Portfolio evidence pack generated.")
    print(f"Report: {OUT_MD.relative_to(ROOT)}")
    print(f"Local machine output (do not commit): {OUT_JSON.relative_to(ROOT)}")
    print(f"H1 formation dates: {bt['formation_dates']}; top10 lift: {fmt(bt['top10_lift'])}")
    print("No trades executed; Ridge implementation untouched.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
