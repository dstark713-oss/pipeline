from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from scripts.experiments.stock_picking.config import ADJUSTED_DB_PATH
from scripts.experiments.stock_picking.data import load_price_history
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


def load_adjusted_prices(panel: pd.DataFrame) -> tuple[pd.DataFrame, pd.DatetimeIndex]:
    tickers = sorted(set(panel["secid"].astype(str).str.upper().unique()) | set(WATCHLIST))
    start = pd.Timestamp(panel["tradedate"].min()) - pd.Timedelta(days=400)
    end = pd.Timestamp(panel["tradedate"].max())
    close, calendar = load_price_history(ADJUSTED_DB_PATH, tickers, start, end)
    close = close.sort_index().where(close > 0)
    return close, calendar


def backtest_rs(panel: pd.DataFrame, close: pd.DataFrame) -> dict:
    # Form cohort from the PIT panel at t; obtain lag/forward prices from the
    # adjusted DB, not sparse PIT-panel price cells (names may enter/leave TOP50).
    cohort_by_date = {
        pd.Timestamp(d): set(g["secid"].astype(str).str.upper())
        for d, g in panel.groupby("tradedate", sort=False)
    }
    dates = close.index
    date_to_i = {pd.Timestamp(d): i for i, d in enumerate(dates)}
    records = []
    for formation_date, cohort_names in cohort_by_date.items():
        i = date_to_i.get(formation_date)
        if i is None or i < 240 or i + 20 >= len(dates):
            continue
        d240, d60, d20 = dates[i-240], dates[i-60], dates[i+20]
        eligible = [s for s in cohort_names if s in close.columns]
        if not eligible:
            continue
        p240 = close.loc[d240, eligible]
        p60 = close.loc[d60, eligible]
        p0 = close.loc[formation_date, eligible]
        p20 = close.loc[d20, eligible]
        momentum = p60 / p240 - 1.0
        fwd = p20 / p0 - 1.0
        valid = momentum.notna() & fwd.notna() & np.isfinite(momentum) & np.isfinite(fwd)
        momentum, fwd = momentum.loc[valid], fwd.loc[valid]
        if len(momentum) < 30:
            continue
        ranked = momentum.sort_values(ascending=False, kind="mergesort")
        top, bottom = ranked.index[:10], ranked.index[-10:]
        top_mean, cohort_mean, bottom_mean = float(fwd.loc[top].mean()), float(fwd.mean()), float(fwd.loc[bottom].mean())
        records.append({
            "date": str(formation_date.date()), "cohort_n": int(len(momentum)),
            "top10_h20": top_mean, "cohort_equal_h20": cohort_mean,
            "top10_lift": top_mean-cohort_mean,
            "top10_bottom10_spread": top_mean-bottom_mean
        })
    if not records:
        raise RuntimeError("No valid PIT formation dates for RS hypothesis test.")
    frame = pd.DataFrame(records)
    return {
        "formation_dates": len(records),
        "first_date": records[0]["date"], "last_date": records[-1]["date"],
        "top10_h20": summarize(frame["top10_h20"]),
        "pit_cohort_h20": summarize(frame["cohort_equal_h20"]),
        "top10_lift": summarize(frame["top10_lift"]),
        "top10_bottom10_spread": summarize(frame["top10_bottom10_spread"]),
        "records": records,
        "interpretation": "Descriptive overlapping 20-session outcomes; not independent observations, no transaction costs, no portfolio sizing. Formation cohort is PIT TOP50 at each date; historical lag/forward prices come from adjusted SQLite. Corporate-action/delist handling and execution realism still require audit."
    }


def current_snapshot(panel: pd.DataFrame, close: pd.DataFrame, ranks: dict) -> dict:
    date = close.index[-1]
    result = {"as_of": str(date.date()), "tickers": {}}
    universe = sorted(set(WATCHLIST) | set(ranks["RS 240/60"]) | set(ranks["Ridge H20"]))
    for ticker in universe:
        if ticker not in close.columns:
            continue
        s = close[ticker].dropna()
        if len(s) < 121:
            continue
        latest = float(s.iloc[-1])
        perf = {str(n): float(latest / s.iloc[-n-1] - 1) for n in (20, 60, 120)}
        result["tickers"][ticker] = {
            "last_date": str(s.index[-1].date()), "trailing_return": perf,
            "rs_rank": ranks["RS 240/60"].get(ticker),
            "ridge_rank": ranks["Ridge H20"].get(ticker),
            "fundamental_shortlist": ticker in WATCHLIST
        }
    return result


def sber_bridge() -> dict:
    # Explicit sensitivity assumptions, not point estimates: nominal CoE 20/23/26%
    # (illustrative 17% long sovereign yield reference plus 3/6/9pp equity premium);
    # stable nominal growth 3/5/6%; normalized ROE 16/20/24%.
    coes = [0.20, 0.23, 0.26]
    growth = 0.05
    rows = []
    for roe in (0.16, 0.20, 0.24):
        row = {"normalized_roe": roe}
        for coe in coes:
            row[f"pb_coe_{int(coe*100)}"] = (roe-growth)/(coe-growth) if coe > growth else None
        rows.append(row)
    implied = [(pb*(coe-g)+g) for pb in (0.68,0.76) for coe in (0.20,0.26) for g in (0.03,0.06)]
    return {"rows": rows, "implied_market_roe_min": min(implied), "implied_market_roe_max": max(implied),
            "assumptions": {"coe_scenarios": coes, "growth_fixed_for_matrix": growth,
                            "normalized_roe_scenarios": [0.16,0.20,0.24],
                            "pb_reference": [0.68,0.76], "long_sovereign_yield_reference": 0.17}}


def render(bt: dict, snap: dict, ranks: dict, bridge: dict) -> str:
    lines = [
        "# Portfolio review — reproducible first-pass diagnostics", "",
        f"- Generated locally from existing repository data. PIT latest date: **{snap['as_of']}**.",
        "- Ridge model/training/monitoring is intentionally not modified in this work item.",
        "- Evidence pack, not a transaction instruction. Actual holdings, futures, margin and cash flows must be confirmed by user.", "",
        "## Portfolio starting point (last user-confirmed; not reconfirmed)", "",
        "| Instrument | Weight | Portfolio role |", "|---|---:|---|",
        "| SBER | 5% | Bank equity; credit/ROE/country risk |",
        "| SBLB | 5% | Long-duration OFZ; rates/term-premium/fiscal risk |",
        "| SBMM | ~90% | Liquid carry/opportunity-cost reserve and reported collateral |", "",
        "Marginal capital choice: SBMM, add to existing exposures, or rotate into a better risk-adjusted candidate. No fixed invested quota.", "",
        "## H1 — PIT RS 240/60 contains H20 cross-sectional information", "",
        f"- Formation dates: {bt['formation_dates']} ({bt['first_date']} to {bt['last_date']}).",
        "- Each historical formation date uses its PIT TOP50 cohort; rank by adjusted-price return t-240 to t-60; outcome is t to t+20.",
        f"- Top10 mean H20: {fmt(bt['top10_h20'])}; PIT cohort equal-weight mean H20: {fmt(bt['pit_cohort_h20'])}.",
        f"- Top10 minus cohort mean: {fmt(bt['top10_lift'])}.",
        f"- Top10 minus bottom10 spread: {fmt(bt['top10_bottom10_spread'])}.", "",
        "Overlapping forward windows are dependent. Treat mean/median/hit-rate as descriptive, not significance or expected portfolio return. No fees, liquidity constraints, execution delay, concentration caps or SBMM carry. Cheap hypothesis screen, not proof of investable alpha.", "",
        "## Current shortlist and quant cross-reference", "",
        "| SECID | Fundamental shortlist | RS rank | Ridge rank | 20-session trailing | 60-session trailing | 120-session trailing |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for ticker, v in snap["tickers"].items():
        tr = v["trailing_return"]
        lines.append(f"| {ticker} | {'yes' if v['fundamental_shortlist'] else 'no'} | {v['rs_rank'] or '—'} | {v['ridge_rank'] or '—'} | {fmt_pct(tr['20'])} | {fmt_pct(tr['60'])} | {fmt_pct(tr['120'])} |")
    lines += [
        "", "Ranks nominate diligence only. The seven-name fundamental shortlist is not a PIT historical universe; retrospective performance of these names would be selection-biased. No quant leader auto-promoted to buy.", "",
        "## Portfolio-linked hypotheses and decision gates", "",
        "### H2 — SBER: sustainable ROE supports valuation discount narrowing",
        "- Existing dated valuation memo: 9M26 IFRS net profit RUB 1.5299tn, ROE 24.0%, H20.0 capital ratio 13.7% after RUB 850.2bn Q3 distribution; provider P/B range 0.68–0.76x.",
        "- Bridge to calculate: normalized ROE after credit-cycle adjustment → CoE decomposition (risk-free/sovereign, equity risk, structural risks) → sustainable growth from retention × ROE → justified P/B/residual-income sensitivity → implied market ROE and margin of safety.",
        "- Explicit sensitivity bridge (stable-growth justified P/B = (ROE − g)/(CoE − g), g=5% nominal; CoE scenarios 20/23/26%, normalized ROE 16/20/24%):",
        "- CoE grid is a scenario, not an observed estimate: approximately 17% long sovereign-yield reference plus 3/6/9 percentage-point equity premium. The sovereign yield itself contains inflation/term/liquidity premia and is not a clean risk-free rate.",
        "| Normalized ROE | P/B at CoE 20% | P/B at CoE 23% | P/B at CoE 26% |",
        "|---:|---:|---:|---:|",
        *[f"| {row['normalized_roe']:.0%} | {row['pb_coe_20']:.2f}x | {row['pb_coe_23']:.2f}x | {row['pb_coe_26']:.2f}x |" for row in bridge["rows"]],
        f"- At observed provider P/B 0.68–0.76x, implied sustainable ROE spans approximately {bridge['implied_market_roe_min']:.1%}–{bridge['implied_market_roe_max']:.1%} across CoE 20–26% and nominal g 3–6%.",
        "- Adding SBER increases single-bank and Russian equity beta. Compare incremental expected return against SBMM and correlated futures exposure, not a share-price target.",
        "- Runner computes price horizons and quant ranks but does not fabricate CoE or fair value. Valuation input reconciliation is assigned next.", "",
        "### H3 — SBLB: original duration thesis live but unverified",
        "- Entry thesis: reinvestment-risk hedge and potential capital gain if market yields decline more than priced; total return must beat SBMM after costs/tax.",
        "- Equity panel has no reliable SBLB total-return history or synchronized OFZ curve. Carry/roll-down/duration attribution cannot be honestly tested from this dataset.",
        "- Gate: obtain ETF total-return history, benchmark/holdings/duration and dated OFZ curve; decompose carry, roll-down and yield-change; compare expected return vs SBMM and term-premium stress.", "",
        "### H4 — candidate rotation is portfolio-relative, not momentum chasing",
        "- Combine quant nomination with prior seven-name valuation/scenario/catalyst work, normalized FCF/ROE, valuation, liquidity, factor overlap and stress loss.",
        "- No mechanical 5% allocation to a quant leader. This is a diligence queue, not a rebalance instruction.", "",
        "## Corrected interim portfolio stance", "",
        "**No immediate weight change pending local data validation and valuation completion.** This is not a reaffirmed strategic no-trade: the previous decision was under-researched. Last confirmed weights are temporary operational reference only; SBLB and SBER theses are reopened against marginal SBMM capital.", "",
        "### Allocation decision gates",
        "- SBER add: bridge shows attractive risk-adjusted expected return vs SBMM and stress/margin/overlap checks pass.",
        "- SBER reduce: normalized ROE/credit/capital outlook materially worsens or valuation no longer compensates risk; not one-day price weakness.",
        "- SBLB add: forward curve/total-return decomposition supports excess return over SBMM with acceptable term-premium downside.",
        "- SBLB reduce: thesis invalidation (persistent inflation/fiscal/term-premium repricing or ETF structure/cost issue), not price weakness alone.",
        "- Rotate SBMM only when candidate valuation and whole-portfolio marginal risk dominate liquidity/collateral value.", "",
        "## Limitations and next pass", "",
        "- Adjusted-price history as available; corporate-action, delisting, stale-price and tradability treatment needs audit before interpreting H1 as strategy result.",
        "- No futures positions, broker margin, current holdings/NAV, flows or free collateral are read or inferred.",
        "- Approved macro anchor: Russia stagnation with elevated recession risk, not established recession. Fiscal deficit, restrictive rates and weak civilian private activity weigh on broad risk-taking; sector/company dispersion remains material.",
        "- Next PM pass after user execution: validate H1 output, complete SBER bridge, obtain bond curve/SBLB data, compare marginal 5% alternatives and submit second-pass allocation decision.", ""
    ]
    return chr(10).join(lines)


def fmt(v: dict) -> str:
    if not v or not v.get("n"):
        return "n/a"
    return f"mean {v['mean']:+.3%}; median {v['median']:+.3%}; positive {v['positive_share']:.1%} (n={v['n']})"


def fmt_pct(v) -> str:
    return "—" if v is None or not np.isfinite(v) else f"{v:+.2%}"


def main() -> int:
    panel = load_panel()
    ranks = read_current_ranks()
    close, _calendar = load_adjusted_prices(panel)
    bt = backtest_rs(panel, close)
    snap = current_snapshot(panel, close, ranks)
    bridge = sber_bridge()\n    report = render(bt, snap, ranks, bridge)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(report, encoding="utf-8")
    payload = {"generated": pd.Timestamp.utcnow().isoformat(),
               "hypothesis_h1": {k: v for k, v in bt.items() if k != "records"},
               "snapshot": snap, "ranks": ranks, "sber_bridge": bridge, "records": bt["records"]}
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Portfolio evidence pack generated.")
    print(f"Report: {OUT_MD.relative_to(ROOT)}")
    print(f"Local machine output (do not commit): {OUT_JSON.relative_to(ROOT)}")
    print(f"H1 formation dates: {bt['formation_dates']}; top10 lift: {fmt(bt['top10_lift'])}")
    print("No trades executed; Ridge implementation untouched.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
