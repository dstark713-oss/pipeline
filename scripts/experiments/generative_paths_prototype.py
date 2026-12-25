from __future__ import annotations

"""One-shot LLM-conditioned OHLCV path-generation experiment.

Input: a JSON contract authored by the PM/LLM.
Market data: existing adjusted OHLCV SQLite panel and current RS/Ridge union.
Output: machine-readable results under data/output/... and a Markdown report under docs/....

No daily-pipeline imports, scheduling, broker access, Git writes, or auto-allocation.
Each world is simulated separately. Worlds are pooled only when explicit probabilities
are supplied in the input JSON and sum to one.
"""

import argparse
import json
import re
import sqlite3
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data/processed/moex_daily_adjusted.sqlite"
QUANT_REPORT = ROOT / "docs/tools/rs_ru_stocks/latest.md"
DEFAULT_INPUT = ROOT / "data/input/generative_paths_prototype/llm_scenario.json"
DATA_OUTPUT = ROOT / "data/output/generative_paths_prototype/latest.json"
DOC_OUTPUT = ROOT / "docs/experiments/generative_paths_prototype/latest.md"
CHECKPOINTS = (5, 20, 60, 120, 240)
BOARDS = {"TQBR": 0, "EQBR": 1}
CURRENT_ALLOCATION = {"SBER": 0.035, "TATN": 0.025, "SBMM": 0.94}


def read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError("LLM input JSON root must be an object.")
    return value


def parse_quant_union(path: Path) -> list[str]:
    report = path.read_text(encoding="utf-8")
    headings = list(re.finditer(r"^## .+$", report, re.MULTILINE))
    sections: list[str] = []
    for i, match in enumerate(headings):
        if match.group(0) not in {"## RS 240/60 TOP10", "## Ridge Target B / H20 TOP10"}:
            continue
        end = headings[i + 1].start() if i + 1 < len(headings) else len(report)
        sections.append(report[match.end():end])
    if len(sections) != 2:
        raise RuntimeError("Could not locate current RS and Ridge TOP10 tables in latest.md.")
    names: set[str] = set()
    for section in sections:
        names.update(re.findall(r"^\|\s*\d+\s*\|\s*([A-Z0-9]+)\s*\|", section, re.MULTILINE))
    if len(names) < 10:
        raise RuntimeError(f"Only {len(names)} Quant candidates parsed: {sorted(names)}")
    return sorted(names)


def validate_config(config: dict[str, Any], quant_names: list[str]) -> None:
    required = {"schema_version", "as_of", "paths_per_world", "horizon", "checkpoints",
                "lookback_sessions", "seed", "worlds", "allocations", "cash_model"}
    missing = required - set(config)
    if missing:
        raise ValueError(f"LLM JSON missing required keys: {sorted(missing)}")
    if config["schema_version"] != "1.0":
        raise ValueError("Unsupported schema_version; expected 1.0.")
    if int(config["horizon"]) != 240:
        raise ValueError("Prototype horizon is fixed at 240 sessions.")
    checkpoints = tuple(int(x) for x in config["checkpoints"])
    if checkpoints != CHECKPOINTS:
        raise ValueError(f"checkpoints must be exactly {CHECKPOINTS}.")
    if int(config["paths_per_world"]) < 100:
        raise ValueError("paths_per_world must be at least 100.")
    if int(config["lookback_sessions"]) < 252:
        raise ValueError("lookback_sessions must be at least 252.")
    if not config["worlds"]:
        raise ValueError("At least one world is required.")
    if not config["allocations"]:
        raise ValueError("At least one allocation is required.")

    declared = sorted(str(x).upper() for x in config.get("quant_union", quant_names))
    if declared != sorted(quant_names):
        raise ValueError(
            "LLM JSON quant_union does not match the live RS/Ridge union. "
            f"JSON={declared}; report={sorted(quant_names)}"
        )

    probs = []
    world_names = set()
    for world in config["worlds"]:
        if not isinstance(world, dict) or not world.get("name"):
            raise ValueError("Every world must be an object with a non-empty name.")
        if world["name"] in world_names:
            raise ValueError(f"Duplicate world name: {world['name']}")
        world_names.add(world["name"])
        block = float(world.get("average_block_length", 10.0))
        if block <= 1:
            raise ValueError(f"{world['name']}: average_block_length must be > 1.")
        prob = world.get("probability")
        if prob is not None:
            prob = float(prob)
            if not 0 <= prob <= 1:
                raise ValueError(f"{world['name']}: probability must be between 0 and 1.")
            probs.append(prob)
        adjustment_sets = [world.get("default_asset_adjustment", {})]
        adjustment_sets.extend(world.get("asset_adjustments", {}).values())
        for params in adjustment_sets:
            for key in ("daily_log_drift", "gap_scale", "intraday_scale", "wick_scale", "volume_scale"):
                if key in params and not np.isfinite(float(params[key])):
                    raise ValueError(f"{world['name']}: {key} must be finite.")
            for key in ("gap_scale", "intraday_scale", "wick_scale", "volume_scale"):
                if key in params and float(params[key]) < 0:
                    raise ValueError(f"{world['name']}: {key} cannot be negative.")
        for ticker in world.get("asset_adjustments", {}):
            if ticker not in quant_names:
                raise ValueError(f"{world['name']}: adjustment for non-Quant ticker {ticker}.")
        cash_yield = float(world.get("cash_yield_annual_net", config["cash_model"]["annual_yield_net"]))
        if cash_yield <= -1:
            raise ValueError(f"{world['name']}: cash yield must be > -100%.")

    if probs and (len(probs) != len(config["worlds"]) or not np.isclose(sum(probs), 1.0, atol=1e-8)):
        raise ValueError("World probabilities must either all be null or all be specified and sum to 1.")

    allocation_names = set()
    for allocation in config["allocations"]:
        name = allocation.get("name")
        weights = allocation.get("weights", {})
        if not name or name in allocation_names:
            raise ValueError("Allocation names must be non-empty and unique.")
        allocation_names.add(name)
        if not weights:
            raise ValueError(f"{name}: weights are required.")
        unknown = set(weights) - set(quant_names) - {"SBMM"}
        if unknown:
            raise ValueError(f"{name}: unknown instruments in weights: {sorted(unknown)}")
        if any(float(v) < 0 for v in weights.values()):
            raise ValueError(f"{name}: short weights are not permitted.")
        if not np.isclose(sum(float(v) for v in weights.values()), 1.0, atol=1e-8):
            raise ValueError(f"{name}: weights must sum to 1.")
    if config["cash_model"].get("instrument") != "SBMM":
        raise ValueError("cash_model.instrument must be SBMM.")


def load_ohlcv(db_path: Path, tickers: list[str], lookback: int) -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    if not db_path.exists():
        raise FileNotFoundError(f"Adjusted OHLCV database not found: {db_path}")
    started = time.perf_counter()
    with sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True) as conn:
        conn.execute("PRAGMA query_only=ON")
        cols = {row[1].lower(): row[1] for row in conn.execute('PRAGMA table_info("adjusted_daily_bars")')}
        required = {"secid", "tradedate", "boardid", "adjusted_open", "adjusted_high",
                    "adjusted_low", "adjusted_close"}
        missing = required - set(cols)
        if missing:
            raise RuntimeError(f"adjusted_daily_bars missing columns: {sorted(missing)}")
        volume_col = next((cols[key] for key in ("volume", "vol", "quantity", "qty", "tradevolume") if key in cols), None)
        if volume_col is None:
            raise RuntimeError("No volume column in adjusted_daily_bars; refusing to downgrade from OHLCV to OHLC.")
        fields = [cols[key] for key in ("secid", "tradedate", "boardid", "adjusted_open",
                                        "adjusted_high", "adjusted_low", "adjusted_close")] + [volume_col]
        marks = ",".join("?" for _ in tickers)
        quoted = ", ".join('"' + field + '"' for field in fields)
        sql = (
            f'SELECT {quoted} FROM "adjusted_daily_bars" '
            f'WHERE boardid IN (?, ?) AND secid IN ({marks}) ORDER BY tradedate, secid, boardid'
        )
        bars = pd.read_sql_query(sql, conn, params=["TQBR", "EQBR", *tickers])

    bars.columns = ["secid", "date", "board", "open", "high", "low", "close", "volume"]
    bars["secid"] = bars["secid"].astype(str).str.upper()
    bars["board"] = bars["board"].astype(str).str.upper()
    bars["date"] = pd.to_datetime(bars["date"], errors="coerce")
    for col in ("open", "high", "low", "close", "volume"):
        bars[col] = pd.to_numeric(bars[col], errors="coerce")
    bars = bars.dropna(subset=["date", "secid", "board"])
    bars = bars.loc[~bars["date"].between("2022-02-28", "2022-03-23")].copy()
    px = bars[["open", "high", "low", "close"]]
    bars["_valid"] = (
        px.notna().all(axis=1) & (px > 0).all(axis=1)
        & bars["volume"].notna() & (bars["volume"] >= 0)
        & (bars["high"] >= bars[["open", "close"]].max(axis=1))
        & (bars["low"] <= bars[["open", "close"]].min(axis=1))
        & (bars["high"] >= bars["low"])
    )
    bars["_priority"] = bars["board"].map(BOARDS).fillna(999)
    bars = bars.sort_values(["secid", "date", "_valid", "_priority"],
                            ascending=[True, True, False, True], kind="mergesort")
    bars = bars.drop_duplicates(["secid", "date"]).loc[lambda frame: frame["_valid"]]

    wide = {
        field: bars.pivot(index="date", columns="secid", values=field).sort_index().reindex(columns=tickers)
        for field in ("open", "high", "low", "close", "volume")
    }
    complete = wide["close"].notna().all(axis=1)
    for field in ("open", "high", "low", "volume"):
        complete &= wide[field].notna().all(axis=1)
    previous_close = wide["close"].shift(1)
    complete &= previous_close.notna().all(axis=1)
    dates = wide["close"].index[complete]
    if lookback > 0:
        dates = dates[-lookback:]
    if len(dates) < 252:
        raise RuntimeError(f"Only {len(dates)} common complete OHLCV sessions; at least 252 required.")

    op, hi, lo, cl, vol, prev = [
        wide[field].loc[dates].to_numpy(dtype=np.float64)
        for field in ("open", "high", "low", "close", "volume")
    ] + [previous_close.loc[dates].to_numpy(dtype=np.float64)]

    log_volume = np.log1p(wide["volume"])
    volume_baseline = log_volume.rolling(20, min_periods=5).median()
    relative_volume = (log_volume - volume_baseline).loc[dates].to_numpy(dtype=np.float64)
    relative_volume = np.nan_to_num(relative_volume, nan=0.0, posinf=0.0, neginf=0.0)

    features = {
        "gap": np.log(op / prev),
        "intraday": np.log(cl / op),
        "upper_wick": np.log(hi / np.maximum(op, cl)),
        "lower_wick": np.log(np.minimum(op, cl) / lo),
        "relative_volume": relative_volume,
    }
    for key, values in features.items():
        if not np.isfinite(values).all():
            raise RuntimeError(f"Non-finite values in OHLCV feature {key}.")
    meta = {
        "database": str(db_path.relative_to(ROOT)),
        "volume_column": volume_col,
        "first_session": str(dates[0].date()),
        "last_session": str(dates[-1].date()),
        "common_sessions": int(len(dates)),
        "tickers": tickers,
        "features": list(features),
        "load_seconds": round(time.perf_counter() - started, 3),
    }
    return features, meta


def stationary_indices(rng: np.random.Generator, source_n: int, n_paths: int,
                       horizon: int, mean_block: float) -> np.ndarray:
    result = np.empty((n_paths, horizon), dtype=np.int32)
    result[:, 0] = rng.integers(0, source_n, n_paths)
    restart_probability = 1.0 / mean_block
    for day in range(1, horizon):
        previous = result[:, day - 1]
        continued = previous + 1
        wrapped = continued >= source_n
        if wrapped.any():
            continued[wrapped] = rng.integers(0, source_n, int(wrapped.sum()))
        restart = rng.random(n_paths) < restart_probability
        fresh = rng.integers(0, source_n, n_paths)
        result[:, day] = np.where(restart, fresh, continued)
    return result


def distribution(values: np.ndarray) -> dict[str, float]:
    return {
        "mean": float(np.mean(values)),
        "p05": float(np.quantile(values, .05)),
        "p25": float(np.quantile(values, .25)),
        "median": float(np.median(values)),
        "p75": float(np.quantile(values, .75)),
        "p95": float(np.quantile(values, .95)),
        "probability_positive": float(np.mean(values > 0)),
    }


def running_mdd(nav: np.ndarray) -> np.ndarray:
    with_initial = np.concatenate([np.ones((len(nav), 1)), nav], axis=1)
    drawdowns = with_initial / np.maximum.accumulate(with_initial, axis=1) - 1.0
    return np.minimum.accumulate(drawdowns[:, 1:], axis=1)


def summarize_paths(nav: np.ndarray, checkpoints: tuple[int, ...]) -> dict[str, Any]:
    mdd = running_mdd(nav)
    result: dict[str, Any] = {}
    for horizon in checkpoints:
        index = horizon - 1
        result[str(horizon)] = {
            "return": distribution(nav[:, index] - 1.0),
            "maximum_drawdown": distribution(mdd[:, index]),
        }
    return result


def world_adjustments(world: dict[str, Any], tickers: list[str]) -> dict[str, dict[str, float]]:
    defaults = {
        "daily_log_drift": 0.0,
        "gap_scale": 1.0,
        "intraday_scale": 1.0,
        "wick_scale": 1.0,
        "volume_scale": 1.0,
    }
    global_adjustment = {k: float(v) for k, v in world.get("default_asset_adjustment", {}).items()}
    supplied = world.get("asset_adjustments", {})
    return {
        ticker: {
            **defaults,
            **global_adjustment,
            **{k: float(v) for k, v in supplied.get(ticker, {}).items()},
        }
        for ticker in tickers
    }


def simulate_world(
    features: dict[str, np.ndarray],
    tickers: list[str],
    world: dict[str, Any],
    config: dict[str, Any],
    allocations: list[dict[str, Any]],
) -> dict[str, Any]:
    started = time.perf_counter()
    n_paths = int(config["paths_per_world"])
    horizon = int(config["horizon"])
    checkpoints = tuple(int(x) for x in config["checkpoints"])
    n_source, n_assets = features["gap"].shape
    ticker_index = {ticker: i for i, ticker in enumerate(tickers)}
    mean_block = float(world.get("average_block_length", 10.0))
    adjustments = world_adjustments(world, tickers)
    cash_yield = float(world.get("cash_yield_annual_net", config["cash_model"]["annual_yield_net"]))
    cash_daily = (1.0 + cash_yield) ** (1.0 / 252.0) - 1.0
    cash_curve = (1.0 + cash_daily) ** np.arange(1, horizon + 1)
    rng = np.random.default_rng(int(config["seed"]) + int(world.get("seed_offset", 0)))

    allocation_arrays: dict[str, np.ndarray] = {}
    cash_weights: dict[str, float] = {}
    for allocation in allocations:
        weights = allocation["weights"]
        vector = np.array([float(weights.get(ticker, 0.0)) for ticker in tickers], dtype=np.float64)
        allocation_arrays[allocation["name"]] = vector
        cash_weights[allocation["name"]] = float(weights.get("SBMM", 0.0))

    # Store only horizon checkpoints, not all paths, to keep memory bounded.
    allocation_nav = {
        name: np.empty((n_paths, len(checkpoints)), dtype=np.float32)
        for name in allocation_arrays
    }
    allocation_mdd = {name: np.empty_like(value) for name, value in allocation_nav.items()}
    allocation_stress_nav = {name: np.empty_like(value) for name, value in allocation_nav.items()}
    allocation_stress_mdd = {name: np.empty_like(value) for name, value in allocation_nav.items()}
    asset_returns = np.empty((n_paths, n_assets, len(checkpoints)), dtype=np.float32)

    chunk_size = int(config.get("chunk_size", 256))
    if chunk_size < 1:
        raise ValueError("chunk_size must be positive.")
    done = 0
    while done < n_paths:
        batch = min(chunk_size, n_paths - done)
        ids = stationary_indices(rng, n_source, batch, horizon, mean_block)

        gap = features["gap"][ids].copy()
        intraday = features["intraday"][ids].copy()
        upper = features["upper_wick"][ids].copy()
        lower = features["lower_wick"][ids].copy()
        rel_volume = features["relative_volume"][ids].copy()

        for ticker, i in ticker_index.items():
            adj = adjustments[ticker]
            gap[:, :, i] *= adj["gap_scale"]
            intraday[:, :, i] = (
                intraday[:, :, i] * adj["intraday_scale"]
                + adj["daily_log_drift"]
            )
            upper[:, :, i] *= adj["wick_scale"]
            lower[:, :, i] *= adj["wick_scale"]
            rel_volume[:, :, i] *= adj["volume_scale"]

        # Build a synthetic OHLCV bar path. Close-to-close return is gap + intraday.
        synthetic_open = np.exp(gap)
        synthetic_close = synthetic_open * np.exp(intraday)
        synthetic_high = np.maximum(synthetic_open, synthetic_close) * np.exp(upper)
        synthetic_low = np.minimum(synthetic_open, synthetic_close) * np.exp(-lower)
        synthetic_volume_ratio = np.exp(np.clip(rel_volume, -20.0, 20.0))
        close_path = np.exp(np.cumsum(gap + intraday, axis=1))

        if not all(np.isfinite(x).all() for x in (
            synthetic_open, synthetic_high, synthetic_low, synthetic_close,
            synthetic_volume_ratio, close_path
        )):
            raise RuntimeError(f"Non-finite generated path in world {world['name']}.")

        for j, ticker in enumerate(tickers):
            for k, horizon_day in enumerate(checkpoints):
                asset_returns[done:done + batch, j, k] = close_path[:, horizon_day - 1, j] - 1.0

        for name, weights in allocation_arrays.items():
            cash_weight = cash_weights[name]
            equity_nav = np.einsum("bta,a->bt", close_path, weights)
            nav = equity_nav + cash_weight * cash_curve[None, :]
            mdd = running_mdd(nav)
            stress_nav = equity_nav  # SBMM is zeroed from day 1 in this separate deterministic stress.
            stress_mdd = running_mdd(stress_nav)
            for k, horizon_day in enumerate(checkpoints):
                allocation_nav[name][done:done + batch, k] = nav[:, horizon_day - 1]
                allocation_mdd[name][done:done + batch, k] = mdd[:, horizon_day - 1]
                allocation_stress_nav[name][done:done + batch, k] = stress_nav[:, horizon_day - 1]
                allocation_stress_mdd[name][done:done + batch, k] = stress_mdd[:, horizon_day - 1]

        done += batch

    assets: dict[str, Any] = {}
    for i, ticker in enumerate(tickers):
        assets[ticker] = {
            str(h): distribution(asset_returns[:, i, j].astype(np.float64))
            for j, h in enumerate(checkpoints)
        }

    portfolios: dict[str, Any] = {}
    for allocation in allocations:
        name = allocation["name"]
        portfolios[name] = {
            "weights": allocation["weights"],
            "metrics": {
                str(h): {
                    "return": distribution(allocation_nav[name][:, j].astype(np.float64) - 1.0),
                    "maximum_drawdown": distribution(allocation_mdd[name][:, j].astype(np.float64)),
                }
                for j, h in enumerate(checkpoints)
            },
            "sbmm_zeroing_stress": {
                str(h): {
                    "return": distribution(allocation_stress_nav[name][:, j].astype(np.float64) - 1.0),
                    "maximum_drawdown": distribution(allocation_stress_mdd[name][:, j].astype(np.float64)),
                }
                for j, h in enumerate(checkpoints)
            },
        }

    return {
        "name": world["name"],
        "description": world.get("description", ""),
        "probability": world.get("probability"),
        "average_block_length": mean_block,
        "cash_yield_annual_net": cash_yield,
        "asset_distributions": assets,
        "portfolios": portfolios,
        "runtime_seconds": round(time.perf_counter() - started, 3),
    }


def pooled_world_results(world_results: list[dict[str, Any]], config: dict[str, Any]) -> dict[str, Any] | None:
    probabilities = [world.get("probability") for world in world_results]
    if any(value is None for value in probabilities):
        return None
    weights = np.asarray(probabilities, dtype=np.float64)
    weights /= weights.sum()
    pooled: dict[str, Any] = {}
    checkpoints = config["checkpoints"]
    for allocation in config["allocations"]:
        name = allocation["name"]
        pooled[name] = {}
        for horizon in checkpoints:
            samples = []
            sample_weights = []
            for world, probability in zip(world_results, weights):
                # Approximate weighted mixture using equal number of paths per world.
                # Quantiles are computed from the actual concatenated path-level samples
                # only when raw samples are retained; this prototype reports weighted
                # moments and explicitly does not fabricate pooled quantiles.
                metric = world["portfolios"][name]["metrics"][str(horizon)]["return"]
                samples.append(metric["mean"])
                sample_weights.append(float(probability))
            pooled[name][str(horizon)] = {
                "weighted_mean_return": float(np.average(samples, weights=sample_weights)),
                "world_probabilities": {
                    world["name"]: float(probability)
                    for world, probability in zip(world_results, weights)
                },
                "quantiles": None,
                "note": "Weighted mean only; pooled path-level quantiles are not calculated in this prototype.",
            }
    return pooled


def render_report(payload: dict[str, Any]) -> str:
    lines = [
        "# Generative Paths Prototype",
        "",
        f"- As of: **{payload['input']['as_of']}**",
        f"- OHLCV data through: **{payload['data']['last_session']}**",
        f"- Common complete OHLCV sessions: {payload['data']['common_sessions']}",
        f"- Quant union: {len(payload['data']['tickers'])} names",
        f"- Paths per world: **{payload['simulation']['paths_per_world']:,} × 240 sessions**",
        f"- Worlds: {len(payload['results']['worlds'])}",
        f"- Checkpoints: {', '.join(map(str, payload['simulation']['checkpoints']))} days",
        f"- OHLCV load: {payload['timing']['ohlcv_load_seconds']:.2f}s",
        f"- Simulation total: {payload['timing']['simulation_seconds']:.2f}s",
        f"- Full script: {payload['timing']['total_seconds']:.2f}s",
        "",
        "## LLM assumptions",
        "",
        payload["input"].get("reasoning_summary", "No reasoning summary supplied."),
        "",
    ]
    for world in payload["results"]["worlds"]:
        lines += [
            f"## World: {world['name']}",
            "",
            world.get("description", ""),
            "",
            f"- Explicit probability: {world['probability'] if world['probability'] is not None else 'not assigned'}",
            f"- Average block length: {world['average_block_length']} sessions",
            f"- SBMM net annual yield: {world['cash_yield_annual_net']:.2%}",
            f"- Runtime: {world['runtime_seconds']:.2f}s",
            "",
            "### Portfolio outcomes",
            "",
            "| Allocation | Horizon | Mean | Median | P05 | P95 | Median MDD | P05 MDD |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for name, portfolio in world["portfolios"].items():
            for horizon, metric in portfolio["metrics"].items():
                ret = metric["return"]
                mdd = metric["maximum_drawdown"]
                lines.append(
                    f"| {name} | {horizon}D | {ret['mean']:.2%} | {ret['median']:.2%} "
                    f"| {ret['p05']:.2%} | {ret['p95']:.2%} | {mdd['median']:.2%} | {mdd['p05']:.2%} |"
                )
        lines += [
            "",
            "### SBMM zeroing stress by allocation",
            "",
            "| Allocation | Horizon | Mean return after zeroing | P05 | P95 |",
            "|---|---:|---:|---:|---:|",
        ]
        for name, portfolio in world["portfolios"].items():
            for horizon, metric in portfolio["sbmm_zeroing_stress"].items():
                ret = metric["return"]
                lines.append(
                    f"| {name} | {horizon}D | {ret['mean']:.2%} | {ret['p05']:.2%} | {ret['p95']:.2%} |"
                )
        lines += [
            "",
            "### Instrument outcomes",
            "",
            "| Instrument | " + " | ".join(f"{h}D median" for h in payload["simulation"]["checkpoints"]) + " |",
            "|---|" + "---:|" * len(payload["simulation"]["checkpoints"]),
        ]
        for ticker, metrics in world["asset_distributions"].items():
            medians = [metrics[str(h)]["median"] for h in payload["simulation"]["checkpoints"]]
            lines.append(f"| {ticker} | " + " | ".join(f"{value:.2%}" for value in medians) + " |")
        lines.append("")

    if payload["results"]["probability_weighted_world_means"] is None:
        lines += [
            "## Cross-world aggregation",
            "",
            "Not calculated: the LLM did not assign defensible probabilities to all worlds. "
            "Worlds are shown separately and are not silently averaged.",
            "",
        ]
    else:
        lines += ["## Probability-weighted world means", ""]
        for allocation, horizons in payload["results"]["probability_weighted_world_means"].items():
            lines.append(f"### {allocation}")
            for horizon, result in horizons.items():
                lines.append(f"- {horizon}D weighted mean return: {result['weighted_mean_return']:.2%}")
            lines.append("")

    lines += [
        "## SBMM infrastructure stress",
        "",
        "Separate deterministic stress: SBMM value is zeroed from day 1. No loss probability is assigned.",
        "",
        "## Method and limitations",
        "",
        "- One 240-session path is evaluated at 5/20/60/120/240 days; horizons are not generated separately.",
        "- Portfolio weights are buy-and-hold from the start of the path; no periodic rebalancing is applied.",
        "- All Quant-union instruments share the same sampled source-session indices within each world.",
        "- The LLM JSON controls world definitions, block length, per-instrument drift/scale adjustments, cash yield and portfolio candidates.",
        "- OHLCV bootstrap is empirical and conditional on the supplied transformations; it is not a validated forecast.",
        "- Simulation count reduces Monte Carlo error, not model uncertainty or structural-break risk.",
        "- Worlds without explicit probabilities remain separate; no implicit equal weighting.",
        "- No automatic allocation choice is made. The script reports the candidates supplied in the LLM JSON.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="LLM-conditioned OHLCV path-generation experiment.")
    parser.add_argument("--llm-json", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--database", type=Path, default=DB_PATH)
    parser.add_argument("--quant-report", type=Path, default=QUANT_REPORT)
    parser.add_argument("--data-output", type=Path, default=DATA_OUTPUT)
    parser.add_argument("--docs-output", type=Path, default=DOC_OUTPUT)
    args = parser.parse_args()
    total_started = time.perf_counter()

    config = read_json(args.llm_json)
    quant_names = parse_quant_union(args.quant_report)
    validate_config(config, quant_names)

    features, data_meta = load_ohlcv(args.database, quant_names, int(config["lookback_sessions"]))
    simulation_started = time.perf_counter()
    world_results = [
        simulate_world(features, quant_names, world, config, config["allocations"])
        for world in config["worlds"]
    ]
    simulation_seconds = time.perf_counter() - simulation_started

    payload = {
        "status": "EXPERIMENTAL_NOT_VALIDATED",
        "input": config,
        "data": data_meta,
        "simulation": {
            "paths_per_world": int(config["paths_per_world"]),
            "horizon": 240,
            "checkpoints": list(CHECKPOINTS),
            "method": "joint_multivariate_stationary_block_bootstrap_with_llm_conditioning",
        },
        "results": {
            "worlds": world_results,
            "probability_weighted_world_means": pooled_world_results(world_results, config),
            "sbmm_infrastructure_loss": {
                "probability": None,
                "stress": "SBMM principal and accrued value set to zero from day 1.",
            },
        },
        "timing": {
            "ohlcv_load_seconds": data_meta["load_seconds"],
            "simulation_seconds": round(simulation_seconds, 3),
            # Set before the first render; the first report must never format None.
            "total_seconds": round(time.perf_counter() - total_started, 3),
        },
    }

    args.data_output.parent.mkdir(parents=True, exist_ok=True)
    args.docs_output.parent.mkdir(parents=True, exist_ok=True)
    args.data_output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.docs_output.write_text(render_report(payload) + "\n", encoding="utf-8")
    payload["timing"]["total_seconds"] = round(time.perf_counter() - total_started, 3)
    # Refresh both outputs with the measured end-to-end script runtime.
    args.data_output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.docs_output.write_text(render_report(payload) + "\n", encoding="utf-8")

    print(f"OHLCV through: {data_meta['last_session']} ({data_meta['common_sessions']} common sessions)")
    print(f"Quant union: {len(quant_names)}")
    print(f"Worlds: {len(world_results)}; paths/world: {config['paths_per_world']:,} × 240")
    print(f"OHLCV load: {payload['timing']['ohlcv_load_seconds']:.2f}s")
    print(f"Simulation: {payload['timing']['simulation_seconds']:.2f}s")
    print(f"Total script: {payload['timing']['total_seconds']:.2f}s")
    print(f"Machine-readable report: {args.data_output}")
    print(f"Human-readable report: {args.docs_output}")
    print("Status: EXPERIMENTAL_NOT_VALIDATED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
