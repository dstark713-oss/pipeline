from __future__ import annotations

"""H-FP-004 Dual Momentum spot-proxy TEST + SIGNAL. Owner-run locally."""

import argparse
import json
import math
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
CFG_PATH = ROOT / "data" / "futures_psycho" / "hfp004_dual_momentum_config.json"


def load_config() -> dict:
    return json.loads(CFG_PATH.read_text(encoding="utf-8"))


def fetch_iss_contract_map(url: str, aliases: dict[str, str]) -> tuple[dict, str | None]:
    """Fetch current FORTS stock contract identifiers; no prices or tradability inferred."""
    try:
        rows = []
        start = 0
        limit = 1000
        while True:
            sep = "&" if "?" in url else "?"
            page_url = f"{url}{sep}limit={limit}&start={start}"
            req = urllib.request.Request(
                page_url, headers={"User-Agent": "FuturesPsychoResearch/1.0"}
            )
            with urllib.request.urlopen(req, timeout=20) as response:
                payload = json.loads(response.read().decode("utf-8"))
            block = payload.get("securities", {})
            columns = block.get("columns", [])
            data = block.get("data", [])
            if not columns:
                raise RuntimeError("MOEX ISS securities response has no columns.")
            if not data:
                break
            rows.extend(dict(zip(columns, row)) for row in data)
            start += len(data)
            if len(data) < limit:
                break

        mapping: dict[str, list[dict]] = {}
        for row in rows:
            asset = str(row.get("ASSETCODE") or "").strip().upper()
            secid = str(row.get("SECID") or "").strip().upper()
            if not asset or not secid:
                continue
            ticker = aliases.get(asset, asset)
            mapping.setdefault(ticker, []).append({
                "secid": secid,
                "shortname": row.get("SHORTNAME"),
                "secname": row.get("SECNAME"),
                "last_trade_date": row.get("LASTTRADEDATE"),
                "settlement_date": row.get("SETTLEDATE"),
                "status": row.get("STATUS")
            })
        return mapping, None
    except Exception as exc:
        return {}, f"{type(exc).__name__}: {exc}"


def load_panel(cfg: dict) -> tuple[pd.DataFrame, dict, dict]:
    panel_path = ROOT / cfg["panel_path"]
    frozen_path = ROOT / cfg["universe"]["frozen_stock_universe"]
    if not panel_path.exists():
        raise FileNotFoundError(f"Spot-proxy panel not found: {panel_path}")
    if not frozen_path.exists():
        raise FileNotFoundError(f"Frozen FORTS stock universe not found: {frozen_path}")

    frozen = json.loads(frozen_path.read_text(encoding="utf-8"))
    eligible_stock = frozen.get("eligible_tickers", [])
    if not eligible_stock:
        raise RuntimeError("Frozen FORTS stock universe is empty.")
    allowed_stocks = {str(x["ticker"]).upper() for x in eligible_stock}
    allowed_macro = set(cfg["universe"]["macro_instruments"])
    prefix = cfg["universe"]["stock_prefix"]

    frame = pd.read_parquet(
        panel_path,
        columns=[
            "instrument_id", "observation_date", "close", "continuity_segment",
            "asset_class", "proxy_type"
        ]
    )
    frame["instrument_id"] = frame["instrument_id"].astype(str)
    frame["observation_date"] = pd.to_datetime(
        frame["observation_date"], errors="coerce"
    ).dt.normalize()
    frame["close"] = pd.to_numeric(frame["close"], errors="coerce")
    frame = frame.dropna(subset=["observation_date", "close", "continuity_segment"])
    frame = frame.loc[frame["close"].gt(0)].copy()

    is_stock = frame["instrument_id"].str.startswith(prefix)
    stock_ticker = frame["instrument_id"].str.removeprefix(prefix).str.upper()
    keep_stock = is_stock & stock_ticker.isin(allowed_stocks)
    keep_macro = (~is_stock) & frame["instrument_id"].isin(allowed_macro)
    frame = frame.loc[keep_stock | keep_macro].copy()
    frame = frame.sort_values(
        ["instrument_id", "observation_date"], kind="mergesort"
    ).reset_index(drop=True)

    if frame.empty:
        raise RuntimeError("No observations remain after applying the frozen universe.")
    if frame.duplicated(["instrument_id", "observation_date"]).any():
        raise RuntimeError("Duplicate instrument/date observations in spot-proxy panel.")

    return frame, frozen, {
        "panel_path": cfg["panel_path"],
        "panel_rows": int(len(frame)),
        "instrument_count": int(frame["instrument_id"].nunique()),
        "date_min": frame["observation_date"].min().date().isoformat(),
        "date_max": frame["observation_date"].max().date().isoformat(),
        "stock_universe_snapshot": frozen.get("generated_at_utc"),
        "stock_underlyings": sorted(allowed_stocks),
        "macro_instruments": sorted(allowed_macro)
    }


def add_features(frame: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Group shifts are vectorized; no per-instrument Python loops."""
    grouped = frame.groupby("instrument_id", sort=False, observed=True)
    rel_lb = int(cfg["signal"]["relative_lookback_observations"])
    abs_lb = int(cfg["signal"]["absolute_lookback_observations"])
    if rel_lb != abs_lb:
        raise ValueError("This frozen H-FP-004 specification requires equal 20-observation lookbacks.")

    lag_close = grouped["close"].shift(rel_lb)
    lag_segment = grouped["continuity_segment"].shift(rel_lb)
    continuity_ok = frame["continuity_segment"].eq(lag_segment)
    frame["momentum_log"] = np.log(frame["close"] / lag_close).where(continuity_ok)
    frame["absolute_momentum"] = frame["momentum_log"]

    for horizon in cfg["signal"]["horizons"]:
        fwd_close = grouped["close"].shift(-int(horizon))
        fwd_segment = grouped["continuity_segment"].shift(-int(horizon))
        fwd_ok = frame["continuity_segment"].eq(fwd_segment)
        frame[f"fwd_log_{horizon}"] = np.log(fwd_close / frame["close"]).where(fwd_ok)
        frame[f"fwd_end_{horizon}"] = grouped["observation_date"].shift(-int(horizon)).where(fwd_ok)

    return frame


def wide(frame: pd.DataFrame, value: str, dates: pd.Index, instruments: pd.Index) -> pd.DataFrame:
    return (
        frame.pivot(index="observation_date", columns="instrument_id", values=value)
        .reindex(index=dates, columns=instruments)
    )


def top_n_portfolio(
    score: np.ndarray,
    forward_return: np.ndarray,
    valid: np.ndarray,
    eligible: np.ndarray,
    top_n: int
) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized top-N selection; fewer than N passers leave the unused weight in cash."""
    candidates = valid & eligible
    sortable = np.where(candidates, score, -np.inf)
    order = np.argsort(-sortable, axis=1, kind="stable")[:, :top_n]
    chosen_valid = np.take_along_axis(candidates, order, axis=1)
    chosen_returns = np.take_along_axis(forward_return, order, axis=1)
    counts = chosen_valid.sum(axis=1)
    sums = np.where(chosen_valid, chosen_returns, 0.0).sum(axis=1)
    portfolio = np.divide(
        sums, top_n, out=np.zeros_like(sums, dtype=float), where=counts > 0
    )
    invested_fraction = counts.astype(float) / float(top_n)
    return portfolio, invested_fraction


def equal_weight_portfolio(forward_return: np.ndarray, valid: np.ndarray) -> np.ndarray:
    counts = valid.sum(axis=1)
    sums = np.where(valid, forward_return, 0.0).sum(axis=1)
    return np.divide(
        sums, counts, out=np.zeros_like(sums, dtype=float), where=counts > 0
    )


def block_bootstrap_mean(
    values: np.ndarray,
    block: int,
    reps: int,
    rng: np.random.Generator,
    preserve_gaps: bool = False
) -> dict:
    x = np.asarray(values, dtype=float)
    finite = np.isfinite(x)
    observed = x[finite]
    if len(observed) < max(20, 2 * block):
        return {
            "n": int(len(observed)), "mean": float(np.mean(observed)) if len(observed) else None,
            "lower_95_one_sided": None, "upper_95_one_sided": None,
            "p_one_sided": None, "status": "INSUFFICIENT_SAMPLE"
        }
    series = x if preserve_gaps else observed
    n = len(series)
    blocks = math.ceil(n / block)
    starts = rng.integers(0, n, size=(reps, blocks))
    offsets = np.arange(block)
    indices = (starts[:, :, None] + offsets[None, None, :]) % n
    indices = indices.reshape(reps, -1)[:, :n]
    sampled = series[indices]
    counts = np.isfinite(sampled).sum(axis=1)
    samples = np.divide(
        np.nansum(sampled, axis=1), counts,
        out=np.full(reps, np.nan, dtype=float), where=counts > 0
    )
    mean = float(np.mean(observed))
    centered = series - mean
    null_sampled = centered[indices]
    null_counts = np.isfinite(null_sampled).sum(axis=1)
    null_samples = np.divide(
        np.nansum(null_sampled, axis=1), null_counts,
        out=np.full(reps, np.nan, dtype=float), where=null_counts > 0
    )
    samples = samples[np.isfinite(samples)]
    null_samples = null_samples[np.isfinite(null_samples)]
    p_value = (1.0 + np.count_nonzero(null_samples >= mean)) / (len(null_samples) + 1.0)
    return {
        "n": int(len(observed)), "mean": mean,
        "lower_95_one_sided": float(np.quantile(samples, 0.05)),
        "upper_95_one_sided": float(np.quantile(samples, 0.95)),
        "p_one_sided": float(p_value), "status": "OK"
    }


def spearman_by_row(
    score: np.ndarray, forward_return: np.ndarray, mask: np.ndarray, min_count: int
) -> np.ndarray:
    """Vectorized cross-sectional Spearman IC among absolute-momentum passers."""
    score_rank = pd.DataFrame(np.where(mask, score, np.nan)).rank(
        axis=1, method="average"
    ).to_numpy(dtype=float)
    return_rank = pd.DataFrame(np.where(mask, forward_return, np.nan)).rank(
        axis=1, method="average"
    ).to_numpy(dtype=float)
    counts = mask.sum(axis=1).astype(float)
    score_mean = np.divide(
        np.where(mask, score_rank, 0.0).sum(axis=1), counts,
        out=np.zeros(len(counts), dtype=float), where=counts > 0
    )
    return_mean = np.divide(
        np.where(mask, return_rank, 0.0).sum(axis=1), counts,
        out=np.zeros(len(counts), dtype=float), where=counts > 0
    )
    score_delta = np.where(mask, score_rank - score_mean[:, None], 0.0)
    return_delta = np.where(mask, return_rank - return_mean[:, None], 0.0)
    covariance = np.sum(score_delta * return_delta, axis=1)
    score_variance = np.sum(score_delta * score_delta, axis=1)
    return_variance = np.sum(return_delta * return_delta, axis=1)
    denominator = np.sqrt(score_variance * return_variance)
    return np.divide(
        covariance, denominator,
        out=np.full(len(counts), np.nan, dtype=float),
        where=(counts >= min_count) & (denominator > 0)
    )


def holm_adjust(p_values: list[float | None]) -> list[float | None]:
    # Keep the full pre-registered family size: missing/insufficient tests count as p=1.
    values = [
        float(p) if p is not None and np.isfinite(p) else 1.0
        for p in p_values
    ]
    ordered = sorted(enumerate(values), key=lambda item: item[1])
    adjusted: list[float | None] = [None] * len(values)
    running = 0.0
    m = len(values)
    for rank, (original_index, p_value) in enumerate(ordered):
        running = max(running, min(1.0, (m - rank) * p_value))
        adjusted[original_index] = float(running)
    return adjusted


def portfolio_metrics(returns: np.ndarray, periods_per_year: float) -> dict:
    x = np.asarray(returns, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) < 2:
        return {key: None for key in (
            "mean_return", "sharpe", "calmar", "cagr", "mdd", "volatility",
            "var_5pct", "cvar_5pct", "worst_cohort_return"
        )}
    x = np.clip(x, -0.999999, None)
    equity = np.cumprod(1.0 + x)
    peaks = np.maximum.accumulate(np.r_[1.0, equity])[1:]
    mdd = float(np.min(equity / peaks - 1.0))
    sd = float(np.std(x, ddof=1))
    volatility = float(sd * math.sqrt(periods_per_year))
    sharpe = float(np.mean(x) / sd * math.sqrt(periods_per_year)) if sd > 0 else None
    years = len(x) / periods_per_year
    cagr = float(equity[-1] ** (1.0 / years) - 1.0) if equity[-1] > 0 else None
    calmar = float(cagr / abs(mdd)) if cagr is not None and mdd < 0 else (
        0.0 if cagr is not None else None
    )
    var_5 = float(np.quantile(x, 0.05))
    tail = x[x <= var_5]
    cvar_5 = float(np.mean(tail)) if len(tail) else var_5
    return {
        "mean_return": float(np.mean(x)), "sharpe": sharpe, "calmar": calmar,
        "cagr": cagr, "mdd": mdd, "volatility": volatility,
        "var_5pct": var_5, "cvar_5pct": cvar_5,
        "worst_cohort_return": float(np.min(x))
    }


def select_non_overlapping_dates(
    dates: pd.Index, max_forward_end: pd.Series
) -> np.ndarray:
    """Greedy portfolio-level purge; every strategy uses identical cohort dates."""
    selected = []
    next_entry = None
    for date in dates:
        end_date = max_forward_end.loc[date]
        if pd.isna(end_date):
            continue
        if next_entry is None or date >= next_entry:
            selected.append(date)
            next_entry = end_date
    return np.asarray(selected, dtype="datetime64[ns]")


def build_current_signal(
    frame: pd.DataFrame, cfg: dict, frozen: dict
) -> tuple[dict, dict]:
    latest_date = frame["observation_date"].max()
    latest = frame.loc[frame["observation_date"].eq(latest_date)].copy()
    latest = latest.dropna(subset=["momentum_log"])
    threshold = float(cfg["signal"]["absolute_momentum_threshold"])
    latest["absolute_pass"] = latest["absolute_momentum"].gt(threshold)
    latest = latest.sort_values(
        ["absolute_pass", "momentum_log", "instrument_id"],
        ascending=[False, False, True], kind="mergesort"
    )
    candidates = latest.loc[latest["absolute_pass"]].head(int(cfg["signal"]["top_n"]))

    stock_contracts = {}
    for item in frozen.get("eligible_tickers", []):
        stock_contracts[str(item["ticker"]).upper()] = item.get("forts_contracts", [])

    iss_map, iss_error = fetch_iss_contract_map(
        cfg["universe"]["iss_endpoint"], cfg["universe"]["ticker_aliases"]
    )
    rows = []
    for rank, row in enumerate(candidates.itertuples(index=False), start=1):
        instrument_id = str(row.instrument_id)
        ticker = instrument_id.removeprefix(cfg["universe"]["stock_prefix"]).upper()
        is_stock = instrument_id.startswith(cfg["universe"]["stock_prefix"])
        current_contracts = iss_map.get(ticker, []) if is_stock else []
        rows.append({
            "rank": rank,
            "instrument_id": instrument_id,
            "ticker": ticker if is_stock else None,
            "momentum_20_observations": float(row.momentum_log),
            "absolute_momentum_pass": True,
            "historical_frozen_contracts": stock_contracts.get(ticker, []) if is_stock else [],
            "current_iss_contracts": current_contracts,
            "contract_mapping_status": (
                "CURRENT_ISS_MATCH_FOUND_BUT_NO_FUTURES_QUOTE_OR_MARGIN_DATA"
                if current_contracts else
                "NO_VERIFIED_CURRENT_FORTS_MAPPING_IN_THIS_RUN"
            )
        })

    signal = {
        "as_of_panel_date": latest_date.date().isoformat(),
        "relative_lookback_observations": int(cfg["signal"]["relative_lookback_observations"]),
        "absolute_momentum_threshold": threshold,
        "top_n": int(cfg["signal"]["top_n"]),
        "entry_trigger": (
            "At the latest completed panel observation: 20-observation log momentum > 0 "
            "and rank within the top 3 among all eligible passers."
        ),
        "holding_exit_rule": (
            "Exit at the close after the selected horizon (1 or 5 observations); "
            "no discretionary extension or unregistered stop is part of this hypothesis."
        ),
        "invalidation": (
            "No new entry when absolute momentum is <= 0 or the instrument is outside TOP3; "
            "operationally blocked when a current FORTS contract and executable quote cannot be verified."
        ),
        "candidates": rows,
        "execution_status": "PROXY_CANDIDATES_ONLY_NOT_EXECUTABLE",
        "execution_blockers": [
            "The historical test uses spot/underlying proxy returns, not actual FORTS futures returns.",
            "The current signal has no verified live futures quote, bid/ask spread, margin or executable entry price.",
            "MOEX ISS contract identifiers do not by themselves establish current liquidity or an executable contract."
        ],
        "iss_lookup_error": iss_error
    }
    return signal, {"iss_lookup_error": iss_error}


def run(cfg: dict) -> dict:
    frame, frozen, panel_meta = load_panel(cfg)
    frame = add_features(frame, cfg)

    all_dates = pd.Index(sorted(frame["observation_date"].dropna().unique()))
    split_at = max(1, int(len(all_dates) * (1.0 - float(cfg["evaluation"]["oos_fraction"]))))
    oos_start = pd.Timestamp(all_dates[min(split_at, len(all_dates) - 1)])
    oos_frame = frame.loc[frame["observation_date"].ge(oos_start)].copy()

    instruments = pd.Index(sorted(frame["instrument_id"].unique()))
    oos_dates = pd.Index(sorted(oos_frame["observation_date"].unique()))
    score_wide = wide(oos_frame, "momentum_log", oos_dates, instruments)
    score = score_wide.to_numpy(dtype=float)
    threshold = float(cfg["signal"]["absolute_momentum_threshold"])
    top_n = int(cfg["signal"]["top_n"])
    min_cs = int(cfg["evaluation"]["minimum_cross_section"])
    rng = np.random.default_rng(int(cfg["evaluation"]["seed"]))

    cost_grid = []
    horizon_details = {}
    economic_p_values = []
    economic_keys = []
    ic_p_values = []
    ic_horizons = []

    for horizon in cfg["signal"]["horizons"]:
        fwd_name = f"fwd_log_{int(horizon)}"
        end_name = f"fwd_end_{int(horizon)}"
        fwd_log_wide = wide(oos_frame, fwd_name, oos_dates, instruments)
        end_wide = wide(oos_frame, end_name, oos_dates, instruments)
        fwd_log = fwd_log_wide.to_numpy(dtype=float)
        fwd_simple = np.expm1(fwd_log)
        valid = np.isfinite(score) & np.isfinite(fwd_simple)
        valid_count = valid.sum(axis=1)
        enough = valid_count >= min_cs

        dual_eligible = score > threshold
        ic_values = spearman_by_row(score, fwd_simple, valid & dual_eligible, min_cs)
        ic_stat = block_bootstrap_mean(
            ic_values,
            int(cfg["evaluation"]["bootstrap_block_length"]),
            int(cfg["evaluation"]["bootstrap_replicates"]),
            rng,
            preserve_gaps=True
        )
        ic_p_values.append(ic_stat["p_one_sided"])
        ic_horizons.append(str(horizon))

        pure_return, pure_invested = top_n_portfolio(
            score, fwd_simple, valid, np.ones_like(valid, dtype=bool), top_n
        )
        dual_return, dual_invested = top_n_portfolio(
            score, fwd_simple, valid, dual_eligible, top_n
        )
        equal_weight = equal_weight_portfolio(fwd_simple, valid)

        # pivot/reindex can upcast datetime columns to object because missing
        # cells are inserted as float NaN. Convert the flattened matrix in one
        # vectorized pass, then take the row-wise max on int64 nanoseconds.
        end_values = np.asarray(
            pd.to_datetime(end_wide.to_numpy(dtype=object).ravel(), errors="coerce"),
            dtype="datetime64[ns]"
        ).reshape(end_wide.shape)
        end_ns = end_values.view(np.int64)
        max_end_ns = end_ns.max(axis=1)
        max_end = pd.Series(pd.to_datetime(max_end_ns), index=oos_dates)
        eligible_dates = oos_dates[enough & max_end.notna().to_numpy()]
        cohort_dates = select_non_overlapping_dates(eligible_dates, max_end)
        if len(cohort_dates) < max(20, 2 * int(cfg["evaluation"]["bootstrap_block_length"])):
            horizon_details[str(horizon)] = {
                "status": "INSUFFICIENT",
                "reason": "Too few non-overlapping OOS cohorts for dependence-aware inference.",
                "candidate_cohort_count": int(len(cohort_dates)),
                "rank_ic": ic_stat
            }
            for comparison in (
                "dual_minus_pure_rs", "dual_minus_equal_weight", "dual_minus_cash"
            ):
                economic_keys.append(f"H{horizon}:{comparison}")
                economic_p_values.append(None)
            continue

        date_positions = oos_dates.get_indexer(pd.to_datetime(cohort_dates))
        dual_gross = dual_return[date_positions]
        pure_gross = pure_return[date_positions]
        ew_gross = equal_weight[date_positions]
        dual_fraction = dual_invested[date_positions]
        dual_counts = np.rint(dual_fraction * top_n).astype(int)

        spacing = float(np.mean(np.diff(oos_dates.get_indexer(pd.to_datetime(cohort_dates))))) if len(cohort_dates) > 1 else float(horizon)
        periods_per_year = float(cfg["evaluation"]["annualization"]) / max(spacing, 1.0)

        primary_cost = float(cfg["evaluation"]["primary_cost_round_trip_bps"]) / 10000.0
        dual_primary = dual_gross - primary_cost * dual_fraction
        pure_primary = pure_gross - primary_cost
        ew_primary = ew_gross - primary_cost
        cash_primary = np.zeros_like(dual_primary)

        comparisons = {
            "dual_minus_pure_rs": dual_primary - pure_primary,
            "dual_minus_equal_weight": dual_primary - ew_primary,
            "dual_minus_cash": dual_primary - cash_primary
        }
        local_stats = {}
        for name, values in comparisons.items():
            stat = block_bootstrap_mean(
                values,
                int(cfg["evaluation"]["bootstrap_block_length"]),
                int(cfg["evaluation"]["bootstrap_replicates"]),
                rng
            )
            local_stats[name] = stat
            economic_keys.append(f"H{horizon}:{name}")
            economic_p_values.append(stat["p_one_sided"])

        for cost_bps in cfg["costs"]["round_trip_bps"]:
            cost = float(cost_bps) / 10000.0
            dual_net = dual_gross - cost * dual_fraction
            pure_net = pure_gross - cost
            ew_net = ew_gross - cost
            dual_metrics = portfolio_metrics(dual_net, periods_per_year)
            pure_metrics = portfolio_metrics(pure_net, periods_per_year)
            ew_metrics = portfolio_metrics(ew_net, periods_per_year)
            cost_grid.append({
                "horizon": int(horizon),
                "round_trip_cost_bps": int(cost_bps),
                "cohort_count": int(len(cohort_dates)),
                "mean_cohort_spacing_sessions": spacing,
                "annualization_periods_per_year": periods_per_year,
                "dual_mean_return": dual_metrics["mean_return"],
                "dual_sharpe": dual_metrics["sharpe"],
                "dual_calmar": dual_metrics["calmar"],
                "dual_cagr": dual_metrics["cagr"],
                "dual_mdd": dual_metrics["mdd"],
                "dual_volatility": dual_metrics["volatility"],
                "dual_var_5pct": dual_metrics["var_5pct"],
                "dual_cvar_5pct": dual_metrics["cvar_5pct"],
                "dual_worst_cohort_return": dual_metrics["worst_cohort_return"],
                "dual_average_invested_fraction": float(np.mean(dual_fraction)),
                "dual_average_positions": float(np.mean(dual_counts)),
                "dual_one_way_turnover": float(np.mean(dual_fraction)),
                "dual_round_trip_turnover": float(2.0 * np.mean(dual_fraction)),
                "pure_rs_mean_return": pure_metrics["mean_return"],
                "pure_rs_sharpe": pure_metrics["sharpe"],
                "pure_rs_calmar": pure_metrics["calmar"],
                "pure_rs_cagr": pure_metrics["cagr"],
                "pure_rs_mdd": pure_metrics["mdd"],
                "pure_rs_volatility": pure_metrics["volatility"],
                "pure_rs_var_5pct": pure_metrics["var_5pct"],
                "pure_rs_cvar_5pct": pure_metrics["cvar_5pct"],
                "pure_rs_worst_cohort_return": pure_metrics["worst_cohort_return"],
                "pure_rs_one_way_turnover": 1.0,
                "pure_rs_round_trip_turnover": 2.0,
                "equal_weight_mean_return": ew_metrics["mean_return"],
                "equal_weight_sharpe": ew_metrics["sharpe"],
                "equal_weight_calmar": ew_metrics["calmar"],
                "equal_weight_cagr": ew_metrics["cagr"],
                "equal_weight_mdd": ew_metrics["mdd"],
                "equal_weight_volatility": ew_metrics["volatility"],
                "equal_weight_var_5pct": ew_metrics["var_5pct"],
                "equal_weight_cvar_5pct": ew_metrics["cvar_5pct"],
                "equal_weight_worst_cohort_return": ew_metrics["worst_cohort_return"],
                "equal_weight_one_way_turnover": 1.0,
                "equal_weight_round_trip_turnover": 2.0,
                "cash_mean_return": 0.0,
                "dual_minus_pure_mean": float(np.mean(dual_net - pure_net)),
                "dual_minus_equal_weight_mean": float(np.mean(dual_net - ew_net)),
                "dual_minus_cash_mean": float(np.mean(dual_net))
            })

        details = {
            "status": "PENDING_HOLM",
            "rank_ic": ic_stat,
            "oos_cohort_count": int(len(cohort_dates)),
            "mean_cohort_spacing_sessions": spacing,
            "primary_cost_round_trip_bps": int(cfg["evaluation"]["primary_cost_round_trip_bps"]),
            "primary_comparisons": local_stats,
            "dual_primary_metrics": portfolio_metrics(dual_primary, periods_per_year),
            "pure_rs_primary_metrics": portfolio_metrics(pure_primary, periods_per_year),
            "equal_weight_primary_metrics": portfolio_metrics(ew_primary, periods_per_year),
            "cash_primary_metrics": portfolio_metrics(cash_primary, periods_per_year),
            "average_dual_invested_fraction": float(np.mean(dual_fraction)),
            "average_dual_positions": float(np.mean(dual_counts))
        }
        horizon_details[str(horizon)] = details

    ic_adjusted = holm_adjust(ic_p_values)
    for horizon_key, adjusted_p in zip(ic_horizons, ic_adjusted):
        horizon_details[horizon_key]["rank_ic"]["p_holm_fwer"] = adjusted_p

    economic_adjusted = holm_adjust(economic_p_values)
    for key, adjusted_p in zip(economic_keys, economic_adjusted):
        horizon_key, comparison_key = key.split(":", 1)
        details = horizon_details[horizon_key]
        if "primary_comparisons" in details:
            details["primary_comparisons"][comparison_key]["p_holm_fwer"] = adjusted_p

    for horizon_key, details in horizon_details.items():
        stats = details.get("primary_comparisons")
        ic = details["rank_ic"]
        if stats is None:
            details["status"] = (
                "KILLED" if ic["status"] == "OK" and ic["mean"] is not None and ic["mean"] <= 0
                else "INSUFFICIENT"
            )
            continue
        ic_gate = (
            ic["status"] == "OK"
            and ic["mean"] is not None and ic["mean"] > 0
            and ic["lower_95_one_sided"] is not None and ic["lower_95_one_sided"] > 0
            and ic.get("p_holm_fwer") is not None
            and ic["p_holm_fwer"] < float(cfg["evaluation"]["alpha"])
        )
        gates = []
        for comparison in ("dual_minus_pure_rs", "dual_minus_equal_weight", "dual_minus_cash"):
            item = stats[comparison]
            lb = item["lower_95_one_sided"]
            p_adj = item.get("p_holm_fwer")
            gates.append(
                item["status"] == "OK"
                and lb is not None and lb > 0
                and p_adj is not None and p_adj < float(cfg["evaluation"]["alpha"])
            )
        metrics = details["dual_primary_metrics"]
        positive_metrics = (
            metrics["mean_return"] is not None and metrics["mean_return"] > 0
            and metrics["sharpe"] is not None and metrics["sharpe"] > 0
            and metrics["calmar"] is not None and metrics["calmar"] > 0
        )
        if ic_gate and all(gates) and positive_metrics:
            details["status"] = "SURVIVED"
        elif (
            ic["status"] == "OK" and ic["mean"] is not None and ic["mean"] <= 0
        ) or any(
            stats[name]["status"] == "OK"
            and stats[name]["mean"] is not None and stats[name]["mean"] <= 0
            for name in ("dual_minus_pure_rs", "dual_minus_equal_weight", "dual_minus_cash")
        ) or (metrics["mean_return"] is not None and metrics["mean_return"] <= 0):
            details["status"] = "KILLED"
        else:
            details["status"] = "INSUFFICIENT"

    current_signal, current_meta = build_current_signal(frame, cfg, frozen)
    survived_horizons = [
        int(h) for h, item in horizon_details.items() if item.get("status") == "SURVIVED"
    ]
    if not survived_horizons:
        current_signal["execution_status"] = "NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED"
        current_signal["candidates"] = []
    elif not current_signal["candidates"]:
        current_signal["execution_status"] = "NO_CURRENT_PROXY_TRIGGER"
    current_signal["surviving_horizons"] = survived_horizons

    result = {
        "experiment_id": cfg["experiment_id"],
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "specification": {
            "relative_lookback_observations": int(cfg["signal"]["relative_lookback_observations"]),
            "absolute_lookback_observations": int(cfg["signal"]["absolute_lookback_observations"]),
            "absolute_momentum_threshold": threshold,
            "top_n": top_n,
            "horizons": [int(x) for x in cfg["signal"]["horizons"]],
            "costs_round_trip_bps": [int(x) for x in cfg["costs"]["round_trip_bps"]],
            "primary_cost_round_trip_bps": int(cfg["evaluation"]["primary_cost_round_trip_bps"]),
            "oos_fraction": float(cfg["evaluation"]["oos_fraction"]),
            "multiple_testing": (
                "Rank IC: Holm FWER 5% across H1/H5; economic paired comparisons: "
                "Holm FWER 5% across three benchmarks x H1/H5"
            )
        },
        "scope": "SPOT/UNDERLYING PROXY RESEARCH ONLY; NOT FORTS FUTURES PNL OR AN EXECUTABLE SIGNAL",
        "oos_start": oos_start.date().isoformat(),
        "panel": panel_meta,
        "horizon_results": horizon_details,
        "cost_grid": cost_grid,
        "current_signal": current_signal,
        "iss_lookup": current_meta,
        "limitations": [
            "Historical prices are spot/underlying proxies, not actual FORTS futures prices or roll-adjusted futures returns.",
            "Current FORTS stock contract identifiers are informational only; no live futures quote, bid/ask, multiplier, margin or executable entry is verified.",
            "Macro proxy-to-FORTS contract mappings are not verified by this experiment.",
            "Current FORTS listing membership is used as a frozen eligibility proxy; historical point-in-time membership is not reconstructed.",
            "Holding horizons count each instrument's own observed rows, not a certified common FORTS session calendar.",
            "The primary confirmatory cost is 10 bps round trip; 20-50 bps are pre-registered stress scenarios, not additional hypothesis searches."
        ]
    }

    out_json = ROOT / cfg["outputs"]["json"]
    out_csv = ROOT / cfg["outputs"]["csv"]
    report_path = ROOT / cfg["outputs"]["report"]
    out_json.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8"
    )
    pd.DataFrame(cost_grid).to_csv(out_csv, index=False, encoding="utf-8-sig")

    lines = [
        "# H-FP-004 Dual Momentum: spot-proxy TEST + SIGNAL",
        "",
        f"- Generated UTC: {result['generated_at_utc']}",
        f"- OOS start: {result['oos_start']}",
        f"- Instruments: {panel_meta['instrument_count']}",
        f"- Panel date range: {panel_meta['date_min']} .. {panel_meta['date_max']}",
        f"- Confirmatory cost: {result['specification']['primary_cost_round_trip_bps']} bps round trip",
        f"- Cost stress: {', '.join(map(str, result['specification']['costs_round_trip_bps']))} bps round trip",
        f"- Horizons: {', '.join(map(str, result['specification']['horizons']))} observations",
        "",
        "> Proxy research only. This report does not establish FORTS futures performance or an executable trade.",
        "",
        "## Frozen rule",
        "",
        "At each observation, calculate 20-observation log momentum. Keep instruments with absolute momentum strictly above 0; rank those passers by the same 20-observation momentum; hold up to TOP3 LONG. If fewer than three pass, only available passers are held and unused weight remains cash. No SHORT positions.",
        "",
        "## Confirmatory results at 10 bps round trip",
        "",
        "| Horizon | Status | IC mean | IC lower 95% | IC Holm p | Cohorts | Dual mean | Dual Sharpe | Dual Calmar | vs pure RS LB / Holm p | vs EW LB / Holm p | vs cash LB / Holm p |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"
    ]
    for horizon in cfg["signal"]["horizons"]:
        item = horizon_details.get(str(horizon), {})
        ic = item.get("rank_ic", {})
        fmt = lambda value: "NA" if value is None else f"{value:.5f}"
        if "primary_comparisons" not in item:
            lines.append(
                f"| {horizon} | {item.get('status', 'INSUFFICIENT')} | "
                f"{fmt(ic.get('mean'))} | {fmt(ic.get('lower_95_one_sided'))} | "
                f"{fmt(ic.get('p_holm_fwer'))} | {item.get('candidate_cohort_count', 0)} | "
                f"NA | NA | NA | NA | NA | NA |"
            )
            continue
        comps = item["primary_comparisons"]
        metrics = item["dual_primary_metrics"]
        lines.append(
            f"| {horizon} | {item['status']} | {fmt(ic.get('mean'))} | "
            f"{fmt(ic.get('lower_95_one_sided'))} | {fmt(ic.get('p_holm_fwer'))} | "
            f"{item['oos_cohort_count']} | {fmt(metrics['mean_return'])} | {fmt(metrics['sharpe'])} | {fmt(metrics['calmar'])} | "
            f"{fmt(comps['dual_minus_pure_rs']['lower_95_one_sided'])} / {fmt(comps['dual_minus_pure_rs'].get('p_holm_fwer'))} | "
            f"{fmt(comps['dual_minus_equal_weight']['lower_95_one_sided'])} / {fmt(comps['dual_minus_equal_weight'].get('p_holm_fwer'))} | "
            f"{fmt(comps['dual_minus_cash']['lower_95_one_sided'])} / {fmt(comps['dual_minus_cash'].get('p_holm_fwer'))} |"
        )

    lines += [
        "",
        "## Portfolio risk and turnover at 10 bps",
        "",
        "| H | MDD | Volatility | VaR 5% | CVaR 5% | Worst cohort | Avg positions | Round-trip turnover |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|"
    ]
    for horizon in cfg["signal"]["horizons"]:
        item = horizon_details.get(str(horizon), {})
        if "dual_primary_metrics" not in item:
            continue
        risk = item["dual_primary_metrics"]
        fmt = lambda value: "NA" if value is None else f"{value:.5f}"
        lines.append(
            f"| {horizon} | {fmt(risk['mdd'])} | {fmt(risk['volatility'])} | "
            f"{fmt(risk['var_5pct'])} | {fmt(risk['cvar_5pct'])} | "
            f"{fmt(risk['worst_cohort_return'])} | {fmt(item['average_dual_positions'])} | "
            f"{fmt(2.0 * item['average_dual_invested_fraction'])} |"
        )

    lines += [
        "",
        "## Cost sensitivity",
        "",
        "| H | RT bps | Dual mean | Dual Sharpe | Dual Calmar | Dual CVaR 5% | Dual RT turnover | Pure RS mean | Equal-weight mean |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|"
    ]
    for row in cost_grid:
        fmt = lambda value: "NA" if value is None else f"{value:.5f}"
        lines.append(
            f"| {row['horizon']} | {row['round_trip_cost_bps']} | "
            f"{fmt(row['dual_mean_return'])} | {fmt(row['dual_sharpe'])} | "
            f"{fmt(row['dual_calmar'])} | {fmt(row['dual_cvar_5pct'])} | "
            f"{fmt(row['dual_round_trip_turnover'])} | {fmt(row['pure_rs_mean_return'])} | "
            f"{fmt(row['equal_weight_mean_return'])} |"
        )

    lines += ["", "## Current proxy candidates", ""]
    lines.append(f"- Panel signal date: {current_signal['as_of_panel_date']}")
    lines.append(f"- Execution status: {current_signal['execution_status']}")
    lines.append(f"- Surviving horizons: {current_signal['surviving_horizons']}")
    lines.append(f"- Entry trigger: {current_signal['entry_trigger']}")
    lines.append(f"- Holding/exit: {current_signal['holding_exit_rule']}")
    lines.append(f"- Invalidation: {current_signal['invalidation']}")
    if current_signal["candidates"]:
        lines += [
            "",
            "| Rank | Instrument | 20-observation momentum | Current ISS contracts | Contract mapping |",
            "|---:|---|---:|---|---|"
        ]
        for row in current_signal["candidates"]:
            lines.append(
                f"| {row['rank']} | {row['instrument_id']} | "
                f"{row['momentum_20_observations']:.5f} | "
                f"{', '.join(x['secid'] for x in row['current_iss_contracts']) or 'not mapped'} | "
                f"{row['contract_mapping_status']} |"
            )
    else:
        lines.append("No current candidates are emitted.")
    lines += ["", "## Limitations", *[f"- {x}" for x in result["limitations"]], ""]
    report_path.write_text("\n".join(lines), encoding="utf-8")

    print("JSON:", out_json)
    print("CSV:", out_csv)
    print("Report:", report_path)
    print("Horizon statuses:", {k: v.get("status") for k, v in horizon_details.items()})
    print("Current signal:", current_signal["execution_status"])
    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the frozen H-FP-004 Dual Momentum historical test and current proxy signal."
    )
    parser.add_argument("--config", type=Path, default=CFG_PATH)
    args = parser.parse_args()
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    run(cfg)


if __name__ == "__main__":
    main()
