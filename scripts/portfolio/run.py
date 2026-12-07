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


def risk_snapshot(close: pd.DataFrame, snap: dict) -> dict:
    # Historical risk diagnostics only. The completed RS validation is not rerun.
    names = [name for name in snap["tickers"] if name in close.columns]
    px = close[names].tail(253)
    returns = px.pct_change().replace([np.inf, -np.inf], np.nan)
    metrics = {}
    for name in names:
        series = returns[name].dropna()
        prices = px[name].dropna()
        if len(series) < 60 or len(prices) < 61:
            continue
        downside = series.clip(upper=0.0)
        drawdown = prices / prices.cummax() - 1.0
        metrics[name] = {
            "observations": int(len(series)),
            "annualized_volatility": float(series.std(ddof=1) * np.sqrt(252)),
            "annualized_downside_deviation": float(np.sqrt(np.mean(np.square(downside)) * 252)),
            "max_drawdown_252": float(drawdown.min()),
            "return_252": float(prices.iloc[-1] / prices.iloc[0] - 1.0),
            "corr_sber": float(series.corr(returns["SBER"])) if "SBER" in returns.columns and name != "SBER" else (1.0 if name == "SBER" else None),
        }
    return {
        "window_sessions": int(len(returns)),
        "metrics": metrics,
        "note": "252-session historical estimates from adjusted closes; not forecasts, not a complete portfolio covariance model, and not a position-size recommendation.",
    }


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


def render(snap: dict, ranks: dict, bridge: dict, risk: dict) -> str:
    lines = [
        "# Portfolio review — marginal allocation evidence pack", "",
        f"- Generated locally from existing repository data. PIT latest date: **{snap['as_of']}**.",
        "- Ridge model/training/monitoring is intentionally not modified.",
        "- Existing RS validation is consumed as completed research; this runner does not rerun it.",
        "- Evidence pack, not a transaction instruction. Actual holdings, futures, margin and cash flows must be confirmed by user.", "",
        "## Historical execution reference (2026-12-02; current state not reconfirmed)", "",
        "| Instrument | Reported weight at initial loading | Portfolio role |", "|---|---:|---|",
        "| SBER | 5% | Bank equity; credit/ROE/country risk |",
        "| SBLB | 5% | Long-duration OFZ; rates/term-premium/fiscal risk |",
        "| SBMM | ~90% residual | Liquid carry/opportunity-cost reserve and reported collateral |", "",
        "These were initial execution weights, not a strategic target, equal-weight rule, default tranche or future sizing anchor. The 5% heuristic is retired. Current positions, NAV, futures, margin and cash flows are not reconfirmed.", "",
        "Marginal capital choice: retain SBMM, add to an existing exposure, or open a new candidate. The process has no preset allocation step.", "",
        "## Existing quant research — consumed, not rerun", "",
        "- Current RS 240/60 and Ridge ranks are read from the existing research report. The RS validation is considered completed in the research phase and is not recalculated by this portfolio runner.",
        "- Ranks nominate candidates only. They do not encode expected return, valuation, portfolio fit or position size.", "",
        "## Current shortlist and quant cross-reference", "",
        "| SECID | Fundamental shortlist | RS rank | Ridge rank | 20-session trailing | 60-session trailing | 120-session trailing |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for ticker, v in snap["tickers"].items():
        tr = v["trailing_return"]
        lines.append(f"| {ticker} | {'yes' if v['fundamental_shortlist'] else 'no'} | {v['rs_rank'] or '—'} | {v['ridge_rank'] or '—'} | {fmt_pct(tr['20'])} | {fmt_pct(tr['60'])} | {fmt_pct(tr['120'])} |")
    lines += [
        "", "Ranks nominate diligence only. The seven-name fundamental shortlist is not a PIT historical universe; retrospective performance of these names would be selection-biased. No quant leader auto-promoted to buy.", "",
        "## Historical risk profile — 252 sessions", "",
        "| SECID | 252-session return | Annualized volatility | Downside deviation | Max drawdown | Correlation with SBER |",
        "|---|---:|---:|---:|---:|---:|",
        *[f"| {ticker} | {fmt_pct(v['return_252'])} | {fmt_pct(v['annualized_volatility'])} | {fmt_pct(v['annualized_downside_deviation'])} | {fmt_pct(v['max_drawdown_252'])} | {fmt_pct(v['corr_sber'])} |" for ticker, v in risk["metrics"].items()],
        "",
        "Historical single-name risk diagnostics are not forecasts or a complete portfolio covariance/stress model. They are not mapped to target weights. No 1%, 2.5% or 5% sizing convention is used.", "",
        "## SBER — valuation bridge sensitivity", "",
        "- 9M26 IFRS net profit RUB 1.5299tn, ROE 24.0%, H20.0 capital ratio 13.7% after RUB 850.2bn Q3 distribution; provider P/B range 0.68–0.76x.",
        "- Stable-growth justified P/B = (ROE − g)/(CoE − g), shown as a sensitivity only. g=5% nominal; CoE scenarios 20/23/26%; normalized ROE 16/20/24%.",
        "| Normalized ROE | P/B at CoE 20% | P/B at CoE 23% | P/B at CoE 26% |",
        "|---:|---:|---:|---:|",
        *[f"| {row['normalized_roe']:.0%} | {row['pb_coe_20']:.2f}x | {row['pb_coe_23']:.2f}x | {row['pb_coe_26']:.2f}x |" for row in bridge["rows"]],
        f"- At observed provider P/B 0.68–0.76x, implied sustainable ROE spans approximately {bridge['implied_market_roe_min']:.1%}–{bridge['implied_market_roe_max']:.1%} across CoE 20–26% and nominal g 3–6%.",
        "- CoE grid is a scenario, not an observed estimate: approximately 17% long sovereign-yield reference plus 3/6/9 percentage-point equity premium. The sovereign yield itself contains inflation/term/liquidity premia and is not a clean risk-free rate.", "",
        "## SBLB — working baseline retained", "",
        "- The current PM cycle does not reopen SBLB or spend priority research capacity on a full curve decomposition. The existing economic thesis is treated as sufficiently robust relative to the alternatives for this review.",
        "- Reopen only if inflation/fiscal/term-premium evidence materially changes, ETF structure/costs/liquidity change, or the portfolio needs to rebalance duration and liquidity risk.", "",
        "## Marginal allocation process", "",
        "- Compare SBMM, additions to existing positions and new candidates on forward total return, scenario loss, portfolio overlap, liquidity and collateral opportunity cost.",
        "- No preset percentage, equal-weight rule or rank-to-weight mapping. Position size must be an output of the unified portfolio risk/capital constraints.",
        "- The -15% / -25% / -30% drawdown guide is an intervention protocol, not a per-position loss budget.", "",
        "## Limitations and next pass", "",
        "- Adjusted-price history is used for historical risk diagnostics; corporate-action, delisting, stale-price and tradability treatment still matter.",
        "- The risk table is single-name only. Current spot holdings, futures notional, NAV, free/reserved collateral and an explicit incremental stress-loss budget are not available in this report.",
        "- Approved macro anchor: Russia stagnation with elevated recession risk, not established recession. Fiscal deficit, restrictive rates and weak civilian private activity weigh on broad risk-taking; sector/company dispersion remains material.",
        "- Candidate fundamental screen: docs/portfolio/quant_candidate_marginal_review_2026-12-07.md.",
        "- Next PM pass: complete normalized economics for SIBN/CNRU/DOMRF/FLOT, keep FESH gated pending operating recovery, then combine portfolio stress/covariance with current holdings and futures. No preset allocation step.", ""
    ]
    return chr(10).join(lines)

def fmt_pct(v) -> str:
    return "—" if v is None or not np.isfinite(v) else f"{v:+.2%}"


def main() -> int:
    panel = load_panel()
    ranks = read_current_ranks()
    close, _calendar = load_adjusted_prices(panel)
    snap = current_snapshot(panel, close, ranks)
    risk = risk_snapshot(close, snap)
    bridge = sber_bridge()
    report = render(snap, ranks, bridge, risk)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(report, encoding="utf-8")
    payload = {
        "generated": pd.Timestamp.utcnow().isoformat(),
        "snapshot": snap,
        "ranks": ranks,
        "sber_bridge": bridge,
        "historical_risk": risk,
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Portfolio evidence pack generated.")
    print(f"Report: {OUT_MD.relative_to(ROOT)}")
    print(f"Local machine output (do not commit): {OUT_JSON.relative_to(ROOT)}")
    print("No trades executed; RS research was not rerun; Ridge implementation untouched.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
