from __future__ import annotations

import numpy as np
import pandas as pd

RETURN_BLOCKS = ((0, 5), (5, 20), (20, 60), (60, 120), (120, 240))
BETA_WINDOW = 120
RESIDUAL_BLOCKS = ((0, 20), (20, 240))
SIGMA_WINDOW = 60


def _rank01(values: pd.Series, *, ascending: bool = True) -> pd.Series:
    valid = values.notna()
    result = pd.Series(np.nan, index=values.index, dtype="float64")
    n = int(valid.sum())
    if n == 1:
        result.loc[valid] = 0.5
    elif n > 1:
        ranks = values.loc[valid].rank(method="average", ascending=ascending)
        result.loc[valid] = (ranks - 1.0) / (n - 1.0)
    return result


def _benchmark_matrix(returns: pd.DataFrame, panel: pd.DataFrame, calendar: pd.DatetimeIndex) -> pd.DataFrame:
    """LOO daily panel benchmark using membership from the prior session (PIT-safe)."""
    cohorts = {date: set(frame["secid"].astype(str).str.upper())
               for date, frame in panel.groupby("tradedate", sort=False)}
    benchmark = pd.DataFrame(np.nan, index=calendar, columns=returns.columns, dtype="float64")
    for pos in range(1, len(calendar)):
        return_date, membership_date = calendar[pos], calendar[pos - 1]
        members = sorted(name for name in cohorts.get(membership_date, set()) if name in returns.columns)
        if not members:
            continue
        vals = returns.loc[return_date, members].dropna()
        if vals.empty:
            continue
        total, count = float(vals.sum()), int(vals.size)
        benchmark.loc[return_date, :] = total / count
        for secid in members:
            own = returns.at[return_date, secid]
            if pd.notna(own) and secid in vals.index:
                benchmark.at[return_date, secid] = (total - float(own)) / (count - 1) if count > 1 else np.nan
            else:
                benchmark.at[return_date, secid] = total / count
    return benchmark


def _rolling_sum(frame: pd.DataFrame, window: int, shift: int = 0) -> pd.DataFrame:
    return frame.rolling(window=window, min_periods=window).sum().shift(shift)


def _rolling_beta(returns: pd.DataFrame, benchmark: pd.DataFrame, window: int) -> pd.DataFrame:
    result = pd.DataFrame(np.nan, index=returns.index, columns=returns.columns, dtype="float64")
    for secid in returns.columns:
        cov = returns[secid].rolling(window=window, min_periods=window).cov(benchmark[secid])
        var = benchmark[secid].rolling(window=window, min_periods=window).var(ddof=1)
        result[secid] = cov / var.where(var > 0)
    return result


def build_features(panel: pd.DataFrame, close: pd.DataFrame, calendar: pd.DatetimeIndex) -> pd.DataFrame:
    """Build the approved ten-feature Price & Market Baseline, one row per PIT panel key."""
    required = {"tradedate", "secid", "rank"}
    missing = required - set(panel.columns)
    if missing:
        raise ValueError(f"PIT panel is missing required columns: {sorted(missing)}")
    panel = panel.copy()
    panel["tradedate"] = pd.to_datetime(panel["tradedate"], errors="coerce")
    panel["secid"] = panel["secid"].astype(str).str.upper()
    panel["rank"] = pd.to_numeric(panel["rank"], errors="coerce")
    panel = panel.dropna(subset=["tradedate", "secid"]).sort_values(["tradedate", "secid"])
    if panel.duplicated(["tradedate", "secid"]).any():
        raise ValueError("PIT panel contains duplicate date/security rows.")
    calendar = pd.DatetimeIndex(pd.to_datetime(calendar)).sort_values().unique()
    close = close.copy()
    close.index = pd.DatetimeIndex(pd.to_datetime(close.index))
    close.columns = close.columns.astype(str).str.upper()
    close = close.sort_index()
    if close.index.has_duplicates or close.columns.has_duplicates:
        raise ValueError("Close matrix must have unique dates and securities.")
    close = close.apply(pd.to_numeric, errors="coerce").where(lambda x: x > 0)
    close = close.reindex(index=calendar, columns=sorted(set(panel["secid"])))
    if len(calendar) < 2:
        raise ValueError("At least two source-calendar sessions are required.")
    returns = np.log(close / close.shift(1)).where(close.notna() & close.shift(1).notna())
    returns.iloc[0] = np.nan
    benchmark = _benchmark_matrix(returns, panel, calendar)

    matrices: dict[str, pd.DataFrame] = {
        f"ret_block_{a}_{b}": _rolling_sum(returns, b - a, shift=a)
        for a, b in RETURN_BLOCKS
    }
    beta = _rolling_beta(returns, benchmark, BETA_WINDOW)
    matrices["beta_120"] = beta
    for a, b in RESIDUAL_BLOCKS:
        own = _rolling_sum(returns, b - a, shift=a)
        market = _rolling_sum(benchmark, b - a, shift=a)
        matrices[f"residual_{a}_{b}"] = own - beta * market
    matrices["sigma_60"] = np.sqrt(_rolling_sum(returns.pow(2), SIGMA_WINDOW))
    matrices["pit_rank"] = panel.pivot(index="tradedate", columns="secid", values="rank").reindex(
        index=calendar, columns=returns.columns)
    matrices["rs_240_60_reference"] = _rolling_sum(returns, 180, shift=60)

    raw = panel[["tradedate", "secid"]].rename(columns={"tradedate": "formation_date"}).copy()
    date_pos = calendar.get_indexer(raw["formation_date"])
    sec_pos = returns.columns.get_indexer(raw["secid"])
    if (date_pos < 0).any() or (sec_pos < 0).any():
        raise ValueError("A PIT panel key is absent from the source calendar or price matrix.")
    for name, matrix in matrices.items():
        raw[name] = matrix.to_numpy()[date_pos, sec_pos]

    mapping = {
        **{f"ret_block_{a}_{b}": f"feature_ret_block_{a}_{b}_rank" for a, b in RETURN_BLOCKS},
        "beta_120": "feature_beta_120_rank",
        "residual_0_20": "feature_residual_0_20_rank",
        "residual_20_240": "feature_residual_20_240_rank",
        "sigma_60": "feature_sigma_60_rank",
        "pit_rank": "feature_pit_liquidity_rank",
    }
    output = raw[["formation_date", "secid"]].copy()
    for raw_name, output_name in mapping.items():
        output[output_name] = raw.groupby("formation_date", sort=False)[raw_name].transform(
            lambda values: _rank01(values, ascending=(raw_name != "pit_rank")))
    output["reference_rs_240_60_rank"] = raw.groupby("formation_date", sort=False)[
        "rs_240_60_reference"].transform(lambda values: _rank01(values))
    expected = panel[["tradedate", "secid"]].rename(columns={"tradedate": "formation_date"})
    if len(output) != len(expected) or output.duplicated(["formation_date", "secid"]).any():
        raise AssertionError("Feature output is not one-to-one with PIT panel keys.")
    if set(map(tuple, output[["formation_date", "secid"]].to_numpy())) != set(
            map(tuple, expected[["formation_date", "secid"]].to_numpy())):
        raise AssertionError("Feature output keys differ from PIT panel keys.")
    return output.sort_values(["formation_date", "secid"]).reset_index(drop=True)
