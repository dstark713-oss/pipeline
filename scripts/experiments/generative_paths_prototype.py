from __future__ import annotations

"""Temporary experiment only. Not imported by the daily Portfolio Agent pipeline.

Generates 10,000 joint 240-session OHLCV paths by stationary block-bootstrap
resampling of the current Quant-union panel. The same source-session indices
are used for every instrument, preserving observed cross-sectional dependence.
Outputs are local-only under data/output/generative_paths_prototype/.
"""

import argparse
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data/processed/moex_daily_adjusted.sqlite"
REPORT_PATH = ROOT / "docs/tools/rs_ru_stocks/latest.md"
OUTPUT_DIR = ROOT / "data/output/generative_paths_prototype"

CHECKPOINTS = (5, 20, 60, 120, 240)
CURRENT = {"SBER": 0.035, "TATN": 0.025, "SBMM": 0.94}
CASH_YIELD = 0.13  # PM assumption: 13% net annualized, not a verified fund quote.
BOARDS = {"TQBR": 0, "EQBR": 1}


def quant_union(report_path: Path) -> list[str]:
    report = report_path.read_text(encoding="utf-8")
    headings = list(re.finditer(r"^## .+$", report, re.MULTILINE))
    sections = []
    for i, match in enumerate(headings):
        if match.group(0) not in {"## RS 240/60 TOP10", "## Ridge Target B / H20 TOP10"}:
            continue
        end = headings[i + 1].start() if i + 1 < len(headings) else len(report)
        sections.append(report[match.end():end])
    if len(sections) != 2:
        raise RuntimeError("Could not parse both current RS and Ridge tables from latest.md.")
    names: set[str] = set()
    for section in sections:
        names.update(re.findall(r"^\|\s*\d+\s*\|\s*([A-Z0-9]+)\s*\|", section, re.MULTILINE))
    if len(names) < 10:
        raise RuntimeError(f"Only {len(names)} Quant names parsed; expected at least 10.")
    return sorted(names)


def load_ohlcv(db_path: Path, tickers: list[str], lookback: int) -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    if not db_path.exists():
        raise FileNotFoundError(f"Adjusted database not found: {db_path}")
    with sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        conn.execute("PRAGMA query_only=ON")
        cols = {r[1].lower(): r[1] for r in conn.execute('PRAGMA table_info("adjusted_daily_bars")')}
        required = {"secid", "tradedate", "boardid", "adjusted_open", "adjusted_high",
                    "adjusted_low", "adjusted_close"}
        missing = required - set(cols)
        if missing:
            raise RuntimeError(f"adjusted_daily_bars missing columns: {sorted(missing)}")
        vol_col = next((cols[x] for x in ("volume", "vol", "quantity", "qty", "tradevolume") if x in cols), None)
        if vol_col is None:
            raise RuntimeError("No volume column in adjusted_daily_bars; refusing to downgrade from OHLCV to OHLC.")
        fields = [cols[x] for x in ("secid", "tradedate", "boardid", "adjusted_open",
                                    "adjusted_high", "adjusted_low", "adjusted_close")] + [vol_col]
        marks = ",".join("?" for _ in tickers)
        sql = (
            f'SELECT {", ".join(chr(34)+x+chr(34) for x in fields)} FROM adjusted_daily_bars '
            f'WHERE boardid IN (?, ?) AND secid IN ({marks}) ORDER BY tradedate, secid, boardid'
        )
        bars = pd.read_sql_query(sql, conn, params=["TQBR", "EQBR", *tickers])

    bars.columns = ["secid", "date", "board", "open", "high", "low", "close", "volume"]
    bars["secid"] = bars["secid"].astype(str).str.upper()
    bars["board"] = bars["board"].astype(str).str.upper()
    bars["date"] = pd.to_datetime(bars["date"], errors="coerce")
    for c in ("open", "high", "low", "close", "volume"):
        bars[c] = pd.to_numeric(bars[c], errors="coerce")
    bars = bars.dropna(subset=["date", "secid", "board"])
    bars = bars.loc[~bars["date"].between("2022-02-28", "2022-03-23")].copy()
    prices = bars[["open", "high", "low", "close"]]
    bars["_valid"] = (
        prices.notna().all(axis=1) & (prices > 0).all(axis=1)
        & bars["volume"].notna() & (bars["volume"] >= 0)
        & (bars["high"] >= bars[["open", "close"]].max(axis=1))
        & (bars["low"] <= bars[["open", "close"]].min(axis=1))
        & (bars["high"] >= bars["low"])
    )
    bars["_priority"] = bars["board"].map(BOARDS).fillna(999)
    bars = bars.sort_values(["secid", "date", "_valid", "_priority"],
                            ascending=[True, True, False, True], kind="mergesort")
    bars = bars.drop_duplicates(["secid", "date"]).loc[lambda x: x["_valid"]]

    wide = {
        c: bars.pivot(index="date", columns="secid", values=c).sort_index().reindex(columns=tickers)
        for c in ("open", "high", "low", "close", "volume")
    }
    common = wide["close"].notna().all(axis=1)
    for c in ("open", "high", "low", "volume"):
        common &= wide[c].notna().all(axis=1)
    prev_close = wide["close"].shift(1)
    common &= prev_close.notna().all(axis=1)
    dates = wide["close"].index[common]
    if lookback > 0:
        dates = dates[-lookback:]
    if len(dates) < 252:
        counts = {t: int(wide["close"][t].notna().sum()) for t in tickers}
        raise RuntimeError(f"Only {len(dates)} common complete OHLCV sessions (<252). Coverage: {counts}")

    op, hi, lo, cl, vol, prev = [
        wide[c].loc[dates].to_numpy(dtype=np.float64)
        for c in ("open", "high", "low", "close", "volume")
    ] + [prev_close.loc[dates].to_numpy(dtype=np.float64)]

    logvol = np.log1p(wide["volume"])
    vol_base = logvol.rolling(20, min_periods=5).median()
    vol_rel = (logvol - vol_base).loc[dates].to_numpy(dtype=np.float64)
    vol_rel = np.nan_to_num(vol_rel, nan=0.0, posinf=0.0, neginf=0.0)

    features = {
        "gap": np.log(op / prev),
        "intraday": np.log(cl / op),
        "upper": np.log(hi / np.maximum(op, cl)),
        "lower": np.log(np.minimum(op, cl) / lo),
        "volume_relative": vol_rel,
    }
    for key, value in features.items():
        if not np.isfinite(value).all():
            raise RuntimeError(f"Non-finite OHLCV features in {key}.")
    meta = {
        "database": str(db_path.relative_to(ROOT)),
        "volume_column": vol_col,
        "first_session": str(dates[0].date()),
        "last_session": str(dates[-1].date()),
        "common_sessions": len(dates),
        "tickers": tickers,
        "source_features": list(features),
    }
    return features, meta


def stationary_indices(rng: np.random.Generator, n_source: int, n_paths: int,
                       horizon: int, mean_block: float) -> np.ndarray:
    if n_source < 2 or mean_block <= 1:
        raise ValueError("Need at least two source sessions and mean block length > 1.")
    out = np.empty((n_paths, horizon), dtype=np.int32)
    out[:, 0] = rng.integers(0, n_source, n_paths)
    restart_p = 1.0 / mean_block
    for d in range(1, horizon):
        previous = out[:, d - 1]
        continued = previous + 1
        wrapped = continued >= n_source
        if wrapped.any():
            continued[wrapped] = rng.integers(0, n_source, int(wrapped.sum()))
        restart = rng.random(n_paths) < restart_p
        out[:, d] = np.where(restart, rng.integers(0, n_source, n_paths), continued)
    return out


def distribution(x: np.ndarray) -> dict[str, float]:
    return {
        "mean": float(np.mean(x)), "p05": float(np.quantile(x, .05)),
        "p25": float(np.quantile(x, .25)), "median": float(np.median(x)),
        "p75": float(np.quantile(x, .75)), "p95": float(np.quantile(x, .95)),
        "probability_positive": float(np.mean(x > 0)),
    }


def drawdown(values: np.ndarray) -> np.ndarray:
    full = np.concatenate([np.ones((len(values), 1)), values], axis=1)
    dd = full / np.maximum.accumulate(full, axis=1) - 1.0
    return np.minimum.accumulate(dd[:, 1:], axis=1)


def summarize(returns: np.ndarray, mdd: np.ndarray, checkpoints: tuple[int, ...]) -> dict[str, Any]:
    return {
        str(h): {
            "return": distribution(returns[:, j].astype(float)),
            "maximum_drawdown": {
                "median": float(np.median(mdd[:, j])),
                "p05": float(np.quantile(mdd[:, j], .05)),
                "p25": float(np.quantile(mdd[:, j], .25)),
            },
        }
        for j, h in enumerate(checkpoints)
    }


def simulate(features: dict[str, np.ndarray], tickers: list[str], paths: int,
             checkpoints: tuple[int, ...], mean_block: float, cash_yield: float,
             seed: int, chunk: int = 256) -> dict[str, Any]:
    horizon = max(checkpoints)
    n_source, n_assets = features["gap"].shape
    ix = {t: i for i, t in enumerate(tickers)}
    if not {"SBER", "TATN"}.issubset(ix):
        raise RuntimeError("SBER and TATN must both be present in the current Quant union.")

    cash_daily = (1 + cash_yield) ** (1 / 252) - 1
    cash_curve = (1 + cash_daily) ** np.arange(1, horizon + 1)
    cp = np.array(checkpoints) - 1
    equity_grid = np.linspace(0, 1, 21)
    asset_ret = np.empty((paths, n_assets, len(cp)), dtype=np.float32)
    grid_ret = np.empty((21, paths, len(cp)), dtype=np.float32)
    grid_mdd = np.empty_like(grid_ret)
    grid_stress = np.empty_like(grid_ret)
    current_ret = np.empty((paths, len(cp)), dtype=np.float32)
    current_mdd = np.empty_like(current_ret)
    current_stress = np.empty_like(current_ret)
    rng = np.random.default_rng(seed)
    range_sum = 0.0
    volume_mult_sum = 0.0
    feature_count = 0

    current_w = np.zeros(n_assets)
    current_w[ix["SBER"]] = CURRENT["SBER"]
    current_w[ix["TATN"]] = CURRENT["TATN"]

    done = 0
    while done < paths:
        n = min(chunk, paths - done)
        ids = stationary_indices(rng, n_source, n, horizon, mean_block)
        gap = features["gap"][ids]
        intra = features["intraday"][ids]
        upper = features["upper"][ids]
        lower = features["lower"][ids]
        vol_rel = features["volume_relative"][ids]

        open_rel = np.exp(gap)
        close_rel = open_rel * np.exp(intra)
        high_rel = np.maximum(open_rel, close_rel) * np.exp(upper)
        low_rel = np.minimum(open_rel, close_rel) * np.exp(-lower)
        volume_mult = np.exp(np.clip(vol_rel, -20, 20))
        range_sum += float(np.sum(high_rel - low_rel))
        volume_mult_sum += float(np.sum(volume_mult))
        feature_count += int(volume_mult.size)

        rel = np.exp(np.cumsum(gap + intra, axis=1))
        for j, day in enumerate(cp):
            asset_ret[done:done+n, :, j] = (rel[:, day, :] - 1).astype(np.float32)

        basket = rel.mean(axis=2)
        cash = cash_curve[None, :]
        for g, eq in enumerate(equity_grid):
            values = eq * basket + (1 - eq) * cash
            dd = drawdown(values)
            wiped = eq * basket
            for j, day in enumerate(cp):
                grid_ret[g, done:done+n, j] = (values[:, day] - 1).astype(np.float32)
                grid_mdd[g, done:done+n, j] = dd[:, day].astype(np.float32)
                grid_stress[g, done:done+n, j] = (wiped[:, day] - 1).astype(np.float32)

        current_values = np.einsum("bta,a->bt", rel, current_w) + CURRENT["SBMM"] * cash
        current_dd = drawdown(current_values)
        current_wiped = np.einsum("bta,a->bt", rel, current_w)
        for j, day in enumerate(cp):
            current_ret[done:done+n, j] = (current_values[:, day] - 1).astype(np.float32)
            current_mdd[done:done+n, j] = current_dd[:, day].astype(np.float32)
            current_stress[done:done+n, j] = (current_wiped[:, day] - 1).astype(np.float32)
        done += n

    assets = {
        ticker: {str(h): distribution(asset_ret[:, i, j].astype(float))
                 for j, h in enumerate(checkpoints)}
        for i, ticker in enumerate(tickers)
    }
    grid = {}
    for g, eq in enumerate(equity_grid):
        grid[f"{eq:.2f}"] = {
            "equity_fraction": float(eq), "sbmm_fraction": float(1-eq),
            "equal_weight_per_quant_name": float(eq/n_assets),
            "normal": summarize(grid_ret[g], grid_mdd[g], checkpoints),
            "sbmm_zeroing_stress": {
                str(h): distribution(grid_stress[g, :, j].astype(float))
                for j, h in enumerate(checkpoints)
            },
        }

    return {
        "asset_distributions": assets,
        "current_allocation": {
            "weights": {"SBER": CURRENT["SBER"], "TATN": CURRENT["TATN"], "SBMM": CURRENT["SBMM"]},
            "normal": summarize(current_ret, current_mdd, checkpoints),
            "sbmm_zeroing_stress": {
                str(h): distribution(current_stress[:, j].astype(float))
                for j, h in enumerate(checkpoints)
            },
        },
        "equal_weight_quant_union_sweep": grid,
        "cash_model": {
            "annual_net_yield_assumption": cash_yield,
            "infrastructure_loss_probability": None,
            "infrastructure_stress": "SBMM value set to zero from day 1; deterministic stress, no probability assigned.",
        },
        "generated_bar_diagnostics": {
            "mean_high_low_range_vs_previous_close": range_sum / feature_count,
            "mean_volume_multiplier_vs_20_session_median": volume_mult_sum / feature_count,
        },
    }


def write_report(payload: dict[str, Any], out_dir: Path) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    jp, mp = out_dir / "latest.json", out_dir / "latest.md"
    jp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    cps = payload["simulation"]["checkpoints"]
    cur = payload["results"]["current_allocation"]["normal"]
    lines = [
        "# Generative Paths Prototype",
        "",
        f"- Data through: **{payload['data']['last_session']}**",
        f"- Common OHLCV sessions: {payload['data']['common_sessions']}",
        f"- Quant union: {len(payload['data']['tickers'])} names",
        f"- Generated paths: **{payload['simulation']['paths']:,} × 240 sessions**",
        f"- Checkpoints: {', '.join(map(str, cps))} days",
        f"- Average stationary block: {payload['simulation']['average_block_length']} sessions",
        f"- SBMM yield assumption: **{payload['results']['cash_model']['annual_net_yield_assumption']:.1%} net annualized**",
        "",
        "## Current allocation",
        "",
        "| Horizon | Mean | Median | P05 | P95 | Median MDD | P05 MDD |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for h in cps:
        x = cur[str(h)]
        r, d = x["return"], x["maximum_drawdown"]
        lines.append(f"| {h}D | {r['mean']:.2%} | {r['median']:.2%} | {r['p05']:.2%} | {r['p95']:.2%} | {d['median']:.2%} | {d['p05']:.2%} |")
    lines += [
        "",
        "## Equal-weight Quant-union sweep",
        "",
        "Diagnostic only; equal weighting is not a proposed sizing rule.",
        "",
        "| Equity | SBMM | " + " | ".join(f"{h}D median" for h in cps) + " |",
        "|---:|---:|" + "---:|" * len(cps),
    ]
    for row in payload["results"]["equal_weight_quant_union_sweep"].values():
        med = [row["normal"][str(h)]["return"]["median"] for h in cps]
        lines.append(f"| {row['equity_fraction']:.0%} | {row['sbmm_fraction']:.0%} | " + " | ".join(f"{v:.2%}" for v in med) + " |")
    lines += [
        "",
        "## SBMM zeroing stress",
        "",
        "Deterministic infrastructure stress, not a probability-weighted forecast.",
        "",
        "| Horizon | Mean return | P05 | P95 |",
        "|---:|---:|---:|---:|",
    ]
    stress = payload["results"]["current_allocation"]["sbmm_zeroing_stress"]
    for h in cps:
        x = stress[str(h)]
        lines.append(f"| {h}D | {x['mean']:.2%} | {x['p05']:.2%} | {x['p95']:.2%} |")
    lines += [
        "",
        "## Method limits",
        "",
        "- Joint stationary block bootstrap: all names use the same sampled source sessions.",
        "- OHLCV features include overnight gap, intraday close move, upper/lower wick and relative volume.",
        "- One 240-session path is evaluated at 5/20/60/120/240 days; horizons are not generated independently.",
        "- SBMM is not in the OHLCV panel. The 13% net annual yield is a PM assumption, not a verified quote.",
        "- No probability is assigned to SBMM infrastructure loss.",
        "- Historical bootstrap is not a validated forecast. More paths reduce Monte Carlo error, not model error or non-stationarity.",
        "- Equal-weight sweep is a diagnostic surface, not an allocation recommendation or a use of Quant ranks as weights.",
        "",
        "Experimental outputs remain local and are not written to Git.",
    ]
    mp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return jp, mp


def main() -> int:
    p = argparse.ArgumentParser(description="Temporary OHLCV generative-path experiment.")
    p.add_argument("--paths", type=int, default=10_000)
    p.add_argument("--average-block-length", type=float, default=10.0)
    p.add_argument("--lookback-sessions", type=int, default=1260)
    p.add_argument("--cash-yield-annual", type=float, default=CASH_YIELD)
    p.add_argument("--seed", type=int, default=20261225)
    p.add_argument("--database", type=Path, default=DB_PATH)
    p.add_argument("--quant-report", type=Path, default=REPORT_PATH)
    p.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    a = p.parse_args()
    if a.paths <= 0 or a.lookback_sessions < 252:
        p.error("--paths must be positive and lookback must be at least 252 sessions.")
    tickers = quant_union(a.quant_report)
    features, meta = load_ohlcv(a.database, tickers, a.lookback_sessions)
    results = simulate(features, tickers, a.paths, CHECKPOINTS,
                       a.average_block_length, a.cash_yield_annual, a.seed)
    payload = {
        "status": "EXPERIMENTAL_NOT_VALIDATED",
        "data": meta,
        "simulation": {
            "paths": a.paths, "horizon": 240, "checkpoints": list(CHECKPOINTS),
            "average_block_length": a.average_block_length,
            "lookback_sessions": a.lookback_sessions, "seed": a.seed,
            "method": "joint_multivariate_stationary_block_bootstrap",
        },
        "results": results,
    }
    jp, mp = write_report(payload, a.output_dir)
    print(f"Data through: {meta['last_session']} ({meta['common_sessions']} common sessions)")
    print(f"Quant union: {', '.join(tickers)}")
    print(f"Paths: {a.paths:,} × 240; checkpoints: {CHECKPOINTS}")
    print(f"SBMM yield assumption: {a.cash_yield_annual:.1%} net annualized")
    print(f"JSON: {jp}\nReport: {mp}\nStatus: EXPERIMENTAL_NOT_VALIDATED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
