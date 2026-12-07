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
        if len(s) < 121 or s.index[-1] != date:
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
