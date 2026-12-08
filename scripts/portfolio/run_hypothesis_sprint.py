from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from scripts.experiments.stock_picking.config import ADJUSTED_DB_PATH, PANEL_PATH
from scripts.experiments.stock_picking.data import load_panel, load_price_history
from scripts.experiments.stock_picking.targets import build_targets
from scripts.portfolio import test_ridge_1a as h1a


FEATURES_PATH = ROOT / "data/interim/stock_picking/features/level1_features.parquet"
PREDICTIONS_PATH = ROOT / "data/interim/stock_picking/models/combined_model_predictions.parquet"
OUTPUT_PATH = ROOT / "docs/portfolio_management/quant_hypothesis_sprint_2026-12-08.md"

HORIZONS = (5, 20)
RS_LAG = 5
RANK_BANDS = ("TOP10", "11-25", "26-50")
MOVEMENTS = ("improving", "stable", "deteriorating")
MIN_PANEL_COVERAGE = 0.80
MIN_PANEL_NAMES = 40
SELL_OFF_WARMUP = 252
SELL_OFF_QUANTILE = 0.10
EVENT_COOLDOWN = 20
MIN_INDEPENDENT_EVENTS = 20
HAC_LAGS = 20
BOOTSTRAP_BLOCK = 20
BOOTSTRAP_REPS = 5000
BOOTSTRAP_SEED = 20261209


def _safe_mean(values) -> float:
    x = np.asarray(values, dtype="float64")
    x = x[np.isfinite(x)]
    return float(x.mean()) if len(x) else np.nan


def _hac_difference(
    values: np.ndarray,
    group_a: np.ndarray,
    group_b: np.ndarray,
    *,
    max_lags: int = HAC_LAGS,
) -> dict:
    y = np.asarray(values, dtype="float64")
    a = np.asarray(group_a, dtype=bool) & np.isfinite(y)
    b = np.asarray(group_b, dtype=bool) & np.isfinite(y)
    if a.sum() < 2 or b.sum() < 2:
        return {"n_a": int(a.sum()), "n_b": int(b.sum()), "mean_a": _safe_mean(y[a]),
                "mean_b": _safe_mean(y[b]), "difference": np.nan, "se": np.nan,
                "lower": np.nan, "upper": np.nan}
    mean_a, mean_b = float(y[a].mean()), float(y[b].mean())
    difference = mean_a - mean_b
    n = len(y)
    p_a, p_b = a.sum() / n, b.sum() / n
    influence = np.zeros(n, dtype="float64")
    influence[a] += (y[a] - mean_a) / p_a
    influence[b] -= (y[b] - mean_b) / p_b
    stats = h1a._nw_mean(influence, max_lags=max_lags)
    se = float(stats["se"])
    return {
        "n_a": int(a.sum()), "n_b": int(b.sum()),
        "mean_a": mean_a, "mean_b": mean_b, "difference": difference,
        "se": se, "lower": difference - 1.96 * se, "upper": difference + 1.96 * se,
    }


def _block_bootstrap_difference(
    values: np.ndarray,
    group_a: np.ndarray,
    group_b: np.ndarray,
    *,
    seed: int,
    reps: int = BOOTSTRAP_REPS,
    block_length: int = BOOTSTRAP_BLOCK,
) -> dict:
    y = np.asarray(values, dtype="float64")
    a = np.asarray(group_a, dtype=bool) & np.isfinite(y)
    b = np.asarray(group_b, dtype=bool) & np.isfinite(y)
    n = len(y)
    if n == 0 or a.sum() < 2 or b.sum() < 2:
        return {"lower": np.nan, "upper": np.nan, "positive_share": np.nan, "valid_reps": 0}
    rng = np.random.default_rng(seed)
    block = min(block_length, n)
    blocks_needed = int(math.ceil(n / block))
    starts = rng.integers(0, n, size=(reps, blocks_needed))
    offsets = np.arange(block, dtype="int64")
    indices = ((starts[:, :, None] + offsets[None, None, :]) % n)
    indices = indices.reshape(reps, -1)[:, :n]
    ys, aa, bb = y[indices], a[indices], b[indices]
    finite = np.isfinite(ys)
    aa &= finite
    bb &= finite
    count_a, count_b = aa.sum(axis=1), bb.sum(axis=1)
    sum_a = np.where(aa, ys, 0.0).sum(axis=1)
    sum_b = np.where(bb, ys, 0.0).sum(axis=1)
    mean_a = np.divide(sum_a, count_a, out=np.full(reps, np.nan), where=count_a > 0)
    mean_b = np.divide(sum_b, count_b, out=np.full(reps, np.nan), where=count_b > 0)
    diffs = (mean_a - mean_b)
    diffs = diffs[np.isfinite(diffs)]
    if len(diffs) < int(reps * 0.95):
        return {"lower": np.nan, "upper": np.nan, "positive_share": np.nan, "valid_reps": len(diffs)}
    lower, upper = np.quantile(diffs, [0.025, 0.975])
    return {"lower": float(lower), "upper": float(upper),
            "positive_share": float(np.mean(diffs > 0)), "valid_reps": int(len(diffs))}


def _inference_calendar(
    calendar: pd.DatetimeIndex,
    dates: pd.Series | pd.DatetimeIndex,
    values: pd.Series,
    group_a: pd.Series,
    group_b: pd.Series,
    *,
    seed: int,
) -> dict:
    frame = pd.DataFrame({
        "date": pd.to_datetime(dates),
        "value": pd.to_numeric(values, errors="coerce"),
        "a": group_a.astype(bool).to_numpy(),
        "b": group_b.astype(bool).to_numpy(),
    }).set_index("date")
    if frame.index.has_duplicates:
        raise ValueError("Inference frame has duplicate dates.")
    aligned = frame.reindex(calendar)
    y = aligned["value"].to_numpy(float)
    a = aligned["a"].fillna(False).to_numpy(bool)
    b = aligned["b"].fillna(False).to_numpy(bool)
    hac = _hac_difference(y, a, b)
    boot = _block_bootstrap_difference(y, a, b, seed=seed)
    return {**hac, **{f"bootstrap_{k}": v for k, v in boot.items()}}


def _chronological_quartiles(dates: pd.DatetimeIndex) -> dict:
    ordered = pd.DatetimeIndex(dates).sort_values().unique()
    chunks = np.array_split(ordered, 4)
    mapping = {}
    for i, chunk in enumerate(chunks, 1):
        for date in chunk:
            mapping[date] = f"Q{i}"
    return mapping


def _run_1b(features: pd.DataFrame, targets: pd.DataFrame, calendar: pd.DatetimeIndex) -> dict:
    required = {"formation_date", "secid", "reference_rs_240_60_rank"}
    missing = required - set(features.columns)
    if missing:
        raise ValueError(f"1B feature artifact missing columns: {sorted(missing)}")
    feat = features[list(required)].copy()
    feat["formation_date"] = pd.to_datetime(feat["formation_date"], errors="coerce")
    feat["secid"] = feat["secid"].astype(str).str.upper().str.strip()
    feat["reference_rs_240_60_rank"] = pd.to_numeric(feat["reference_rs_240_60_rank"], errors="coerce")
    if feat.duplicated(["formation_date", "secid"]).any():
        raise ValueError("1B features contain duplicate date/SECID keys.")
    feat = feat.loc[
        feat["formation_date"].notna()
        & feat["secid"].ne("")
        & np.isfinite(feat["reference_rs_240_60_rank"].to_numpy(float))
    ].copy()
    if feat.empty:
        raise ValueError("1B has no valid historical RS 240/60 ranks.")

    # Stage 2 rank01 is ascending: 1.0 is strongest, 0.0 is weakest.
    feat["current_rank"] = feat.groupby("formation_date")["reference_rs_240_60_rank"].rank(
        method="average", ascending=False
    )
    date_positions = pd.Series(np.arange(len(calendar)), index=calendar)
    feat["_position"] = feat["formation_date"].map(date_positions)
    lag = feat[["formation_date", "secid", "current_rank", "_position"]].copy()
    lag["formation_date"] = lag["formation_date"].map(
        lambda d: calendar[int(date_positions.loc[d]) + RS_LAG]
        if d in date_positions.index and int(date_positions.loc[d]) + RS_LAG < len(calendar)
        else pd.NaT
    )
    lag = lag.rename(columns={"current_rank": "rank_t_minus_5"}).drop(columns="_position")
    current = feat.merge(lag, on=["formation_date", "secid"], how="left", validate="one_to_one")
    current = current.dropna(subset=["rank_t_minus_5", "current_rank"]).copy()
    current["displacement"] = current["rank_t_minus_5"] - current["current_rank"]
    current["movement"] = np.select(
        [current["displacement"] > 1e-12, current["displacement"] < -1e-12],
        ["improving", "deteriorating"], default="stable"
    )
    current["top10_current"] = current["current_rank"].le(10)
    current["top10_t_minus_5"] = current["rank_t_minus_5"].le(10)
    current["rank_band"] = np.select(
        [current["current_rank"] <= 10,
         current["current_rank"].between(10, 25, inclusive="right"),
         current["current_rank"].between(25, 50, inclusive="right")],
        ["TOP10", "11-25", "26-50"], default="outside"
    )
    current = current.loc[current["rank_band"].isin(RANK_BANDS)].copy()

    target_cols = ["formation_date", "secid", "horizon", "target_relative_return"]
    labels = targets[target_cols].copy()
    current = current.merge(labels, on=["formation_date", "secid"], how="left", validate="one_to_many")
    current = current.loc[current["horizon"].isin(HORIZONS)].copy()
    if current.empty:
        raise ValueError("1B has no observations after joining rank history and H5/H20 outcomes.")

    # Within each date and current-rank band, compare movement classes.
    daily_rows = []
    band_rows = []
    for (date, horizon, band), frame in current.groupby(
        ["formation_date", "horizon", "rank_band"], sort=True
    ):
        means = frame.groupby("movement")["target_relative_return"].mean()
        counts = frame.groupby("movement")["target_relative_return"].count()
        band_rows.append({
            "date": date, "horizon": int(horizon), "band": band,
            "n": int(frame["target_relative_return"].notna().sum()),
            "improving_n": int(counts.get("improving", 0)),
            "stable_n": int(counts.get("stable", 0)),
            "deteriorating_n": int(counts.get("deteriorating", 0)),
            "improving_mean": float(means.get("improving", np.nan)),
            "stable_mean": float(means.get("stable", np.nan)),
            "deteriorating_mean": float(means.get("deteriorating", np.nan)),
        })
    band_frame = pd.DataFrame(band_rows)
    for (date, horizon), frame in band_frame.groupby(["date", "horizon"], sort=True):
        eligible = frame.loc[
            frame[["improving_n", "stable_n", "deteriorating_n"]].gt(0).all(axis=1)
        ]
        if eligible.empty:
            continue
        daily_rows.append({
            "date": date, "horizon": int(horizon),
            "improving_minus_stable": float((eligible["improving_mean"] - eligible["stable_mean"]).mean()),
            "improving_minus_deteriorating": float((eligible["improving_mean"] - eligible["deteriorating_mean"]).mean()),
            "bands_matched": int(len(eligible)),
        })
    daily = pd.DataFrame(daily_rows)
    if daily.empty:
        raise ValueError("1B has no date-level matched rank-band comparisons.")
    all_dates = pd.DatetimeIndex(daily["date"].unique()).sort_values()
    quartiles = _chronological_quartiles(all_dates)
    daily["period"] = daily["date"].map(quartiles)

    results = {}
    for horizon in HORIZONS:
        part = daily.loc[daily["horizon"].eq(horizon)].copy()
        if part.empty:
            results[horizon] = {"status": "BLOCKED", "n_dates": 0}
            continue
        results[horizon] = {"status": "OK", "n_dates": int(len(part))}
        for name, column in (
            ("improving_minus_stable", "improving_minus_stable"),
            ("improving_minus_deteriorating", "improving_minus_deteriorating"),
        ):
            series = part.set_index("date")[column].reindex(calendar)
            stats = h1a._nw_mean(series.to_numpy(float), max_lags=HAC_LAGS)
            boot = h1a._circular_bootstrap_means(
                series.to_numpy(float), reps=BOOTSTRAP_REPS,
                block_length=BOOTSTRAP_BLOCK,
                rng=np.random.default_rng(BOOTSTRAP_SEED + horizon + (0 if "stable" in name else 1)),
            )
            boot = boot[np.isfinite(boot)]
            stats.update({
                "bootstrap_lower": float(np.quantile(boot, 0.025)) if len(boot) else np.nan,
                "bootstrap_upper": float(np.quantile(boot, 0.975)) if len(boot) else np.nan,
                "bootstrap_positive_share": float(np.mean(boot > 0)) if len(boot) else np.nan,
            })
            period_means = part.groupby("period")[column].mean().to_dict()
            stats["period_means"] = period_means
            results[horizon][name] = stats
        results[horizon]["matched_band_dates"] = int(len(part))
    primary = results.get(20, {})
    contrasts = ("improving_minus_stable", "improving_minus_deteriorating")
    enough_periods = all(
        len(primary.get(name, {}).get("period_means", {})) == 4
        and all(value > 0 for value in primary[name]["period_means"].values())
        for name in contrasts
    )
    positive_bounds = all(
        primary.get(name, {}).get("lower", np.nan) > 0
        and primary.get(name, {}).get("bootstrap_lower", np.nan) > 0
        for name in contrasts
    )
    if primary.get("status") != "OK":
        verdict = "INCONCLUSIVE"
    elif positive_bounds and enough_periods:
        verdict = "PASS"
    elif any(primary[name]["mean"] <= 0 for name in contrasts):
        verdict = "REJECT"
    else:
        verdict = "INCONCLUSIVE"
    transition_frame = current.drop_duplicates(["formation_date", "secid"])
    return {
        "verdict": verdict, "results": results, "daily": daily,
        "band_summary": band_frame,
        "sample_rows": int(len(current)),
        "unique_securities": int(current["secid"].nunique()),
        "rank_start": str(current["formation_date"].min().date()),
        "rank_end": str(current["formation_date"].max().date()),
        "movement_counts": current.groupby("movement").size().to_dict(),
        "band_counts": current.groupby("rank_band").size().to_dict(),
        "top10_transitions": {
            "current_top10": int(transition_frame["top10_current"].sum()),
            "prior_top10": int(transition_frame["top10_t_minus_5"].sum()),
            "persistent": int((transition_frame["top10_current"] & transition_frame["top10_t_minus_5"]).sum()),
            "entries": int((transition_frame["top10_current"] & ~transition_frame["top10_t_minus_5"]).sum()),
            "exits": int((~transition_frame["top10_current"] & transition_frame["top10_t_minus_5"]).sum()),
        },
        "mean_bands_matched": float(daily.loc[daily["horizon"].eq(20), "bands_matched"].mean()),
    }


def _panel_daily_returns(panel: pd.DataFrame, close: pd.DataFrame, calendar: pd.DatetimeIndex) -> pd.DataFrame:
    cohorts = {
        pd.Timestamp(date): set(frame["secid"].astype(str).str.upper())
        for date, frame in panel.groupby("tradedate", sort=False)
    }
    rows = []
    for pos in range(1, len(calendar)):
        prior_date, date = calendar[pos - 1], calendar[pos]
        members = sorted(cohorts.get(pd.Timestamp(prior_date), set()))
        if len(members) < MIN_PANEL_NAMES:
            rows.append({"date": date, "panel_return": np.nan, "coverage": 0.0, "valid_names": 0, "cohort_n": len(members)})
            continue
        prior = close.loc[prior_date, members]
        current = close.loc[date, members]
        valid = prior.notna() & current.notna() & prior.gt(0) & current.gt(0)
        simple_returns = current[valid] / prior[valid] - 1.0
        coverage = len(simple_returns) / len(members)
        required = max(MIN_PANEL_NAMES, int(math.ceil(MIN_PANEL_COVERAGE * len(members))))
        value = float(np.log1p(simple_returns.mean())) if len(simple_returns) >= required else np.nan
        rows.append({
            "date": date, "panel_return": value, "coverage": coverage,
            "valid_names": int(len(simple_returns)), "cohort_n": int(len(members)),
        })
    return pd.DataFrame(rows).set_index("date").reindex(calendar)


def _expanding_bottom_decile(series: pd.Series, warmup: int = SELL_OFF_WARMUP) -> tuple[pd.Series, pd.Series]:
    values = pd.to_numeric(series, errors="coerce").to_numpy(float)
    thresholds = np.full(len(values), np.nan)
    extreme = np.zeros(len(values), dtype=bool)
    history: list[float] = []
    for i, value in enumerate(values):
        if len(history) >= warmup and np.isfinite(value):
            threshold = float(np.quantile(history, SELL_OFF_QUANTILE))
            thresholds[i] = threshold
            extreme[i] = value < 0 and value <= threshold
        if np.isfinite(value):
            history.append(float(value))
    return pd.Series(thresholds, index=series.index), pd.Series(extreme, index=series.index)


def _forward_sum(values: pd.Series, horizon: int) -> pd.Series:
    array = pd.to_numeric(values, errors="coerce").to_numpy(float)
    out = np.full(len(array), np.nan)
    for i in range(len(array) - horizon):
        future = array[i + 1:i + horizon + 1]
        if np.isfinite(future).all():
            out[i] = float(future.sum())
    return pd.Series(out, index=values.index)


def _cooldown_events(extreme: pd.Series, cooldown: int = EVENT_COOLDOWN) -> pd.Series:
    flags = extreme.fillna(False).to_numpy(bool)
    selected = np.zeros(len(flags), dtype=bool)
    last_event = -cooldown - 1
    for i, flag in enumerate(flags):
        if flag and i - last_event > cooldown:
            selected[i] = True
            last_event = i
    return pd.Series(selected, index=extreme.index)


def _distribution(values: pd.Series) -> dict:
    x = pd.to_numeric(values, errors="coerce").dropna().to_numpy(float)
    if len(x) == 0:
        return {"n": 0, "mean": np.nan, "median": np.nan, "positive": np.nan,
                "p05": np.nan, "p10": np.nan, "downside": np.nan}
    return {
        "n": int(len(x)), "mean": float(np.mean(x)), "median": float(np.median(x)),
        "positive": float(np.mean(x > 0)), "p05": float(np.quantile(x, 0.05)),
        "p10": float(np.quantile(x, 0.10)), "downside": float(np.mean(x < 0)),
    }


def _run_2a(panel: pd.DataFrame, close: pd.DataFrame, calendar: pd.DatetimeIndex) -> dict:
    daily = _panel_daily_returns(panel, close, calendar)
    daily["trail_5"] = daily["panel_return"].rolling(5, min_periods=5).sum()
    daily["trail_20"] = daily["panel_return"].rolling(20, min_periods=20).sum()
    daily["threshold_5"], daily["extreme_5"] = _expanding_bottom_decile(daily["trail_5"])
    daily["threshold_20"], daily["extreme_20"] = _expanding_bottom_decile(daily["trail_20"])
    daily["future_5"] = _forward_sum(daily["panel_return"], 5)
    daily["future_20"] = _forward_sum(daily["panel_return"], 20)
    daily["ordinary_negative_5"] = daily["trail_5"].lt(0) & ~daily["extreme_5"]
    daily["ordinary_negative_20"] = daily["trail_20"].lt(0) & ~daily["extreme_20"]
    daily["event_5"] = _cooldown_events(daily["extreme_5"])
    daily["event_20"] = _cooldown_events(daily["extreme_20"])

    results = {}
    for state_horizon, outcome_horizon in ((5, 5), (20, 20)):
        state = daily[f"extreme_{state_horizon}"].fillna(False)
        ordinary = daily[f"ordinary_negative_{state_horizon}"].fillna(False)
        outcome = daily[f"future_{outcome_horizon}"]
        valid = outcome.notna()
        state &= valid
        ordinary &= valid
        unconditional = valid
        event = daily[f"event_{state_horizon}"].fillna(False) & valid
        part = daily.loc[valid].copy()
        if state.sum() < 2 or ordinary.sum() < 2:
            results[state_horizon] = {"status": "INCONCLUSIVE", "n_extreme": int(state.sum()),
                                      "n_ordinary": int(ordinary.sum())}
            continue
        y = outcome.to_numpy(float)
        state_mask = state.to_numpy(bool)
        ordinary_mask = ordinary.to_numpy(bool)
        unconditional_mask = unconditional.to_numpy(bool)
        aligned_calendar = pd.DatetimeIndex(daily.index)
        contrast_ordinary = _hac_difference(y, state_mask, ordinary_mask)
        contrast_unconditional = _hac_difference(y, state_mask, unconditional_mask)
        boot_ordinary = _block_bootstrap_difference(
            y, state_mask, ordinary_mask, seed=BOOTSTRAP_SEED + state_horizon
        )
        boot_unconditional = _block_bootstrap_difference(
            y, state_mask, unconditional_mask, seed=BOOTSTRAP_SEED + state_horizon + 100
        )
        episode_outcomes = outcome.loc[event]
        quartiles = _chronological_quartiles(aligned_calendar)
        period = pd.Series(aligned_calendar.map(quartiles), index=aligned_calendar)
        period_contrasts = {"vs_ordinary": {}, "vs_unconditional": {}}
        for label in ("Q1", "Q2", "Q3", "Q4"):
            in_period = period.eq(label)
            state_period = state & in_period
            ordinary_period = ordinary & in_period
            valid_period = valid & in_period
            mean_extreme = _safe_mean(outcome.loc[state_period])
            mean_ordinary = _safe_mean(outcome.loc[ordinary_period])
            mean_unconditional = _safe_mean(outcome.loc[valid_period])
            period_contrasts["vs_ordinary"][label] = mean_extreme - mean_ordinary
            period_contrasts["vs_unconditional"][label] = mean_extreme - mean_unconditional
        results[state_horizon] = {
            "status": "OK",
            "state_distribution": _distribution(outcome.loc[state]),
            "ordinary_distribution": _distribution(outcome.loc[ordinary]),
            "unconditional_distribution": _distribution(outcome.loc[valid]),
            "event_distribution": _distribution(episode_outcomes),
            "event_count": int(event.sum()),
            "extreme_count": int(state.sum()),
            "ordinary_count": int(ordinary.sum()),
            "mean_coverage_extreme": float(daily.loc[state, "coverage"].mean()),
            "mean_coverage_ordinary": float(daily.loc[ordinary, "coverage"].mean()),
            "vs_ordinary": {
                **contrast_ordinary,
                "bootstrap_lower": boot_ordinary["lower"],
                "bootstrap_upper": boot_ordinary["upper"],
                "bootstrap_positive_share": boot_ordinary["positive_share"],
            },
            "vs_unconditional": {
                **contrast_unconditional,
                "bootstrap_lower": boot_unconditional["lower"],
                "bootstrap_upper": boot_unconditional["upper"],
                "bootstrap_positive_share": boot_unconditional["positive_share"],
            },
            "period_contrasts": period_contrasts,
        }

    primary = results.get(5, {})
    enough_events = primary.get("event_count", 0) >= MIN_INDEPENDENT_EVENTS
    positive_inference = all(
        primary.get(key, {}).get("lower", np.nan) > 0
        and primary.get(key, {}).get("bootstrap_lower", np.nan) > 0
        for key in ("vs_ordinary", "vs_unconditional")
    )
    periods_positive = all(
        len(primary.get("period_contrasts", {}).get(key, {})) == 4
        and all(np.isfinite(value) and value > 0
                for value in primary["period_contrasts"][key].values())
        for key in ("vs_ordinary", "vs_unconditional")
    )
    if primary.get("status") != "OK" or not enough_events:
        verdict = "INCONCLUSIVE"
    elif positive_inference and periods_positive:
        verdict = "PASS"
    elif any(primary.get(key, {}).get("difference", 0) <= 0 for key in ("vs_ordinary", "vs_unconditional")):
        verdict = "REJECT"
    else:
        verdict = "INCONCLUSIVE"
    return {
        "verdict": verdict, "results": results, "daily": daily,
        "valid_panel_dates": int(daily["panel_return"].notna().sum()),
        "mean_coverage": float(daily["coverage"].replace(0, np.nan).mean()),
        "date_start": str(daily.index.min().date()), "date_end": str(daily.index.max().date()),
    }


def _fmt_pct(value: float) -> str:
    return "—" if not np.isfinite(value) else f"{value:+.3%}"


def _fmt_num(value: float, digits: int = 3) -> str:
    return "—" if not np.isfinite(value) else f"{value:.{digits}f}"


def _render_1b(result: dict) -> list[str]:
    lines = [
        f"**Verdict: {result['verdict']}**",
        f"- Sample: {result['sample_rows']:,} security-date-horizon rows; {result['unique_securities']} securities; {result['rank_start']} to {result['rank_end']}.",
        f"- Movement counts (security-date-horizon rows): {result['movement_counts']}.",
        f"- Current rank bands (security-date-horizon rows): {result['band_counts']}.",
        f"- TOP10 transitions over 5 sessions: {result['top10_transitions']}.",
        f"- Mean number of rank bands with all three movement classes on a date: {result['mean_bands_matched']:.2f}.",
        "- Rank01 is ordered so 1.0 is strongest. Ordinal rank is reconstructed cross-sectionally; displacement = rank(t−5) − rank(t), so positive means improving.",
        "- Within each date and rank band, H20/H5 outcomes are averaged by movement class. Date-level contrasts then equally average eligible rank bands.",
        f"- Dependence controls: Newey–West lag {HAC_LAGS}; circular block length {BOOTSTRAP_BLOCK} sessions; {BOOTSTRAP_REPS:,} bootstrap replicates.",
        "",
        "| Horizon | Contrast | Dates | Mean difference | NW 95% CI | Bootstrap 95% CI | Bootstrap share > 0 |",
        "|---:|---|---:|---:|---:|---:|---:|",
    ]
    for horizon in HORIZONS:
        item = result["results"].get(horizon, {})
        if item.get("status") != "OK":
            lines.append(f"| H{horizon} | — | 0 | — | — | — | — |")
            continue
        for name, label in (
            ("improving_minus_stable", "Improving − stable"),
            ("improving_minus_deteriorating", "Improving − deteriorating"),
        ):
            stat = item[name]
            lines.append(
                f"| H{horizon} | {label} | {stat['n']} | {_fmt_pct(stat['mean'])} | "
                f"[{_fmt_pct(stat['lower'])}, {_fmt_pct(stat['upper'])}] | "
                f"[{_fmt_pct(stat['bootstrap_lower'])}, {_fmt_pct(stat['bootstrap_upper'])}] | "
                f"{_fmt_num(stat['bootstrap_positive_share'] * 100, 1)}% |"
            )
    lines += ["", "### H20 chronological periods", "",
              "| Contrast | Q1 | Q2 | Q3 | Q4 |", "|---|---:|---:|---:|---:|"]
    for name in ("improving_minus_stable", "improving_minus_deteriorating"):
        stat = result["results"].get(20, {}).get(name, {})
        p = stat.get("period_means", {})
        lines.append(
            f"| {name} | " + " | ".join(_fmt_pct(p.get(q, np.nan)) for q in ("Q1", "Q2", "Q3", "Q4")) + " |"
        )
    return lines


def _render_2a(result: dict) -> list[str]:
    lines = [
        f"**Verdict: {result['verdict']}**",
        f"- Source panel dates: {result['date_start']} to {result['date_end']}; valid daily panel returns: {result['valid_panel_dates']:,}.",
        f"- Mean daily constituent coverage: {result['mean_coverage']:.1%}.",
        f"- Equal-weight panel return uses prior-session PIT membership, arithmetic equal-weight constituent returns expressed as log returns, and requires at least {MIN_PANEL_NAMES} names and {MIN_PANEL_COVERAGE:.0%} coverage.",
        f"- Dependence controls: Newey–West lag {HAC_LAGS}; circular block length {BOOTSTRAP_BLOCK} sessions; {BOOTSTRAP_REPS:,} bootstrap replicates.",
        f"- Extreme state: expanding historical bottom {SELL_OFF_QUANTILE:.0%} threshold, with {SELL_OFF_WARMUP} valid historical observations before classification.",
        f"- Event cooldown: {EVENT_COOLDOWN} sessions; minimum independent primary events for support: {MIN_INDEPENDENT_EVENTS}.",
        "",
        "| State | Extreme days | Cooldown episodes | Episode mean | Daily-state mean | Median | P(positive) | P05 | P10 | Downside frequency |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for horizon in (5, 20):
        item = result["results"].get(horizon, {})
        if item.get("status") != "OK":
            lines.append(f"| trailing {horizon} / forward {horizon} | {item.get('n_extreme', 0)} | 0 | — | — | — | — | — | — | — |")
            continue
        d, e = item["state_distribution"], item["event_distribution"]
        lines.append(
            f"| trailing {horizon} / forward {horizon} | {item['extreme_count']} | {item['event_count']} | "
            f"{_fmt_pct(e['mean'])} | {_fmt_pct(d['mean'])} | {_fmt_pct(d['median'])} | "
            f"{_fmt_num(d['positive'] * 100, 1)}% | {_fmt_pct(d['p05'])} | {_fmt_pct(d['p10'])} | "
            f"{_fmt_num(d['downside'] * 100, 1)}% |"
        )
    for horizon in (5, 20):
        item = result["results"].get(horizon, {})
        if item.get("status") != "OK":
            continue
        lines += [
            "", f"### Trailing {horizon}-session selloff: forward H{horizon} comparisons", "",
            "| Comparison | Mean extreme | Mean control | Difference | NW 95% CI | Block bootstrap 95% CI | Bootstrap share > 0 |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
        for key, label in (("vs_ordinary", "Extreme − ordinary negative"),
                           ("vs_unconditional", "Extreme − unconditional")):
            s = item[key]
            lines.append(
                f"| {label} | {_fmt_pct(s['mean_a'])} | {_fmt_pct(s['mean_b'])} | {_fmt_pct(s['difference'])} | "
                f"[{_fmt_pct(s['lower'])}, {_fmt_pct(s['upper'])}] | "
                f"[{_fmt_pct(s['bootstrap_lower'])}, {_fmt_pct(s['bootstrap_upper'])}] | "
                f"{_fmt_num(s['bootstrap_positive_share'] * 100, 1)}% |"
            )
        lines += ["", "Chronological period contrasts:", "",
                  "| Contrast | Q1 | Q2 | Q3 | Q4 |", "|---|---:|---:|---:|---:|"]
        for key, label in (("vs_ordinary", "Extreme − ordinary negative"),
                           ("vs_unconditional", "Extreme − unconditional")):
            p = item["period_contrasts"][key]
            lines.append("| " + label + " | " + " | ".join(
                _fmt_pct(p.get(q, np.nan)) for q in ("Q1", "Q2", "Q3", "Q4")
            ) + " |")
    return lines


def _render_report(results: dict) -> str:
    lines = [
        "# Portfolio quantitative hypothesis sprint — unified run",
        "",
        "- One invocation executes 1A, 1B and 2A using shared PIT panel, feature, adjusted-price and target loads.",
        "- No model training, Ridge refit, portfolio construction, sizing or trading simulation.",
        "- All returns are adjusted-close log returns; dividend reinvestment and execution costs are not modelled.",
        "- Hypotheses are evaluated independently. A PASS in one does not override a REJECT/INCONCLUSIVE in another.",
        "",
        "## Shared data and execution",
        "",
        f"- PIT panel: {len(results['panel']):,} rows, {results['panel']['tradedate'].nunique():,} dates.",
        f"- Shared target reconstruction: {results['target_rows']:,} rows across H5/H20.",
        f"- Source calendar: {results['calendar_rows']:,} sessions.",
        f"- Ridge OOS audit previously passed; final_lockbox remains excluded.",
        "",
        "## 1A — RS/Ridge agreement",
        "",
    ]
    if results["1A"].get("status") == "OK":
        text = results["1A"]["report"].split("\n", 1)[1]
        text = text.split("\n## Reproduction", 1)[0]
        lines.extend(text.replace("### ", "#### ").replace("## ", "### ").splitlines())
    else:
        lines += [f"**{results['1A'].get('status', 'BLOCKED')}**",
                  results["1A"].get("error", "1A could not run."), ""]
    lines += ["", "## 1B — RS rank displacement", ""]
    if results["1B"].get("status") == "OK":
        lines.extend(_render_1b(results["1B"]))
    else:
        lines += [f"**{results['1B'].get('status', 'BLOCKED')}**",
                  results["1B"].get("error", "1B could not run."), ""]
    lines += ["", "## 2A — broad selloff / panel rebound", ""]
    if results["2A"].get("status") == "OK":
        lines.extend(_render_2a(results["2A"]))
    else:
        lines += [f"**{results['2A'].get('status', 'BLOCKED')}**",
                  results["2A"].get("error", "2A could not run."), ""]
    lines += [
        "",
        "## Combined disposition",
        "",
        "| Hypothesis | Result |",
        "|---|---|",
    ]
    for name in ("1A", "1B", "2A"):
        item = results[name]
        verdict = item.get("verdict", item.get("status", "BLOCKED"))
        lines.append(f"| {name} | {verdict} |")
    lines += [
        "",
        "No hypothesis is promoted into a portfolio position by this report. Any candidate selection, portfolio construction or sizing remains a separate approval step.",
        "",
        "## Reproduction",
        "",
        "    python -m unittest scripts.portfolio.test_ridge_1a_unit scripts.portfolio.test_hypothesis_sprint_unit -v",
        "    python scripts/portfolio/run_hypothesis_sprint.py",
        "",
        "Only this Markdown report is written. Source Parquet/SQLite/model artifacts are read-only.",
        "",
    ]
    return "\n".join(lines)


def run() -> str:
    required = (PANEL_PATH, FEATURES_PATH, ADJUSTED_DB_PATH)
    missing = [str(p.relative_to(ROOT)) for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError("Required shared inputs are missing: " + ", ".join(missing))

    panel = load_panel(PANEL_PATH)
    features = pd.read_parquet(FEATURES_PATH)
    tickers = sorted(panel["secid"].astype(str).str.upper().unique())
    start = pd.Timestamp(panel["tradedate"].min()) - pd.Timedelta(days=600)
    end = pd.Timestamp(panel["tradedate"].max())
    close, calendar = load_price_history(ADJUSTED_DB_PATH, tickers, start, end)
    targets = build_targets(panel, close, calendar, horizons=HORIZONS)

    results = {
        "panel": panel,
        "target_rows": len(targets),
        "calendar_rows": len(calendar),
        "calendar": calendar,
    }

    # 1A is independently gated by the historical Ridge OOS prediction artifact.
    if PREDICTIONS_PATH.exists():
        try:
            predictions = pd.read_parquet(PREDICTIONS_PATH)
            sample, metadata = h1a._prepare_sample(
                panel, predictions, features, close, calendar, targets=targets
            )
            sample, date_groups, overlap = h1a._assign_groups(sample)
            full, by_contrast = h1a._build_contrasts(date_groups, calendar)
            inference = {
                "BOTH − RS-only": h1a._combined_inference(
                    by_contrast["BOTH − RS-only"], seed=h1a.BOOTSTRAP_SEED
                ),
                "BOTH − Ridge-only": h1a._combined_inference(
                    by_contrast["BOTH − Ridge-only"], seed=h1a.BOOTSTRAP_SEED + 1
                ),
            }
            report = h1a._render_report(sample, metadata, overlap, date_groups, full, inference)
            verdict = "PASS" if "\n**PASS**\n" in report else (
                "REJECT" if "\n**REJECT**\n" in report else "INCONCLUSIVE"
            )
            results["1A"] = {"status": "OK", "verdict": verdict, "report": report}
        except Exception as exc:
            results["1A"] = {"status": "BLOCKED", "error": f"{type(exc).__name__}: {exc}"}
    else:
        results["1A"] = {"status": "BLOCKED", "error": "Historical Ridge OOS predictions Parquet is missing."}

    try:
        results["1B"] = {"status": "OK", **_run_1b(features, targets, calendar)}
    except Exception as exc:
        results["1B"] = {"status": "BLOCKED", "error": f"{type(exc).__name__}: {exc}"}

    try:
        results["2A"] = {"status": "OK", **_run_2a(panel, close, calendar)}
    except Exception as exc:
        results["2A"] = {"status": "BLOCKED", "error": f"{type(exc).__name__}: {exc}"}

    return _render_report(results)


def main() -> int:
    try:
        report = run()
    except Exception as exc:
        OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT_PATH.write_text(
            "# Portfolio quantitative hypothesis sprint — unified run\n\n"
            f"**BLOCKED / INVALID RUN**\n\n- Error: {type(exc).__name__}: {exc}\n",
            encoding="utf-8",
        )
        print(f"Sprint blocked: {type(exc).__name__}: {exc}")
        print(f"Diagnostic report: {OUTPUT_PATH.relative_to(ROOT)}")
        return 2
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(report, encoding="utf-8")
    print("Unified hypothesis sprint completed.")
    print(f"Report: {OUTPUT_PATH.relative_to(ROOT)}")
    for marker in ("1A", "1B", "2A"):
        line = next((line for line in report.splitlines() if line.startswith(f"| {marker} |")), "")
        print(line)
    print("No model training or portfolio action; final_lockbox excluded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
