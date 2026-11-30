from __future__ import annotations

import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB = ROOT / "data/processed/moex_daily_adjusted.sqlite"
DEFAULT_MEMBERSHIP = ROOT / "data/processed/top50/top50_membership.parquet"
DEFAULT_OUTPUT = ROOT / "data/interim/dm001"
DEFAULT_DOCS = ROOT / "docs/research/hypothesis_research/results/dm001"

TABLE = "adjusted_daily_bars"
BOARDS = ("TQBR", "EQBR")
BOARD_PRIORITY = {"TQBR": 0, "EQBR": 1}
EXCLUDED_TICKERS = ("GAZC", "GAZS", "GAZT")
SUSPENSION_START = pd.Timestamp("2022-02-28")
SUSPENSION_END = pd.Timestamp("2022-03-23")
DATA_START = "2004-01-01"
WINDOWS = (20, 60, 120, 240)
HORIZONS = (5, 20, 60)
PERIODS = (
    ("2005_2012", "2005-01-01", "2012-12-31"),
    ("2013_2019", "2013-01-01", "2019-12-31"),
    ("2020_2026", "2020-01-01", "2026-12-31"),
)
MIN_IC_COHORT = 10
MIN_QUINTILE_COHORT = 15
MIN_CONTROL_COHORT = 20
DEFAULT_BOOTSTRAP_REPS = 500
RANDOM_SEED = 20261130


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="DM-001: PIT cross-sectional relative-return persistence."
    )
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--membership", type=Path, default=DEFAULT_MEMBERSHIP)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--docs-dir", type=Path, default=DEFAULT_DOCS)
    parser.add_argument("--bootstrap-reps", type=int, default=DEFAULT_BOOTSTRAP_REPS)
    return parser.parse_args()


def readonly_connection(path: Path) -> sqlite3.Connection:
    uri = path.resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True)
    connection.execute("PRAGMA query_only = ON")
    return connection


def load_membership(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"PIT membership not found: {path}")
    frame = pd.read_parquet(path, columns=["tradedate", "secid", "value_60d"])
    frame["tradedate"] = pd.to_datetime(frame["tradedate"], errors="coerce")
    frame["secid"] = frame["secid"].astype(str).str.upper()
    frame["value_60d"] = pd.to_numeric(frame["value_60d"], errors="coerce")
    frame = frame.dropna(subset=["tradedate", "secid"]).copy()
    frame = frame.loc[~frame["secid"].isin(EXCLUDED_TICKERS)]
    frame = frame.sort_values(["tradedate", "secid"]).reset_index(drop=True)
    if frame.empty:
        raise ValueError("PIT membership is empty.")
    if frame.duplicated(["tradedate", "secid"]).any():
        raise ValueError("Duplicate (tradedate, secid) rows in PIT membership.")
    return frame


def load_full_price_history(
    db_path: Path, tickers: list[str]
) -> tuple[pd.DataFrame, pd.DatetimeIndex, dict]:
    """Load adjusted prices for all PIT tickers, including after TOP50 exits."""
    if not db_path.exists():
        raise FileNotFoundError(f"Adjusted MOEX database not found: {db_path}")
    with readonly_connection(db_path) as connection:
        columns = {
            row[1].lower(): row[1]
            for row in connection.execute(f'PRAGMA table_info("{TABLE}")').fetchall()
        }
        required = {
            "secid", "tradedate", "boardid", "adjusted_open",
            "adjusted_high", "adjusted_low", "adjusted_close",
        }
        missing = required - set(columns)
        if missing:
            raise RuntimeError(f"Missing columns in {TABLE}: {sorted(missing)}")

        board_marks = ",".join("?" for _ in BOARDS)
        ticker_marks = ",".join("?" for _ in tickers)
        excluded_marks = ",".join("?" for _ in EXCLUDED_TICKERS)
        fields = [
            "secid", "tradedate", "boardid", "adjusted_open",
            "adjusted_high", "adjusted_low", "adjusted_close",
        ]
        select_sql = ", ".join(f'"{columns[c]}" AS "{c}"' for c in fields)
        query = f"""
            SELECT {select_sql} FROM "{TABLE}"
            WHERE tradedate >= ? AND boardid IN ({board_marks})
              AND secid IN ({ticker_marks}) AND secid NOT IN ({excluded_marks})
            ORDER BY tradedate, secid, boardid
        """
        bars = pd.read_sql_query(
            query, connection,
            params=[DATA_START, *BOARDS, *tickers, *EXCLUDED_TICKERS],
        )
        calendar_frame = pd.read_sql_query(
            f"""SELECT DISTINCT tradedate FROM "{TABLE}"
                WHERE tradedate >= ? AND boardid IN ({board_marks})
                ORDER BY tradedate""",
            connection, params=[DATA_START, *BOARDS],
        )

    if bars.empty or calendar_frame.empty:
        raise RuntimeError("Adjusted database returned no bars or calendar dates.")
    bars["secid"] = bars["secid"].astype(str).str.upper()
    bars["boardid"] = bars["boardid"].astype(str).str.upper()
    bars["tradedate"] = pd.to_datetime(bars["tradedate"], errors="coerce")
    price_fields = ["adjusted_open", "adjusted_high", "adjusted_low", "adjusted_close"]
    for column in price_fields:
        bars[column] = pd.to_numeric(bars[column], errors="coerce")
    bars = bars.dropna(subset=["secid", "boardid", "tradedate"]).copy()
    duplicate = bars.duplicated(["secid", "tradedate", "boardid"], keep=False)
    if duplicate.any():
        sample = bars.loc[duplicate, ["secid", "tradedate", "boardid"]].head(10)
        raise RuntimeError("Duplicate source rows; refusing silent aggregation:\n"
                           + sample.to_string(index=False))

    bars = bars.loc[
        ~bars["tradedate"].between(SUSPENSION_START, SUSPENSION_END)
    ].copy()
    calendar = pd.DatetimeIndex(
        pd.to_datetime(calendar_frame["tradedate"], errors="coerce").dropna().unique()
    ).sort_values()
    calendar = calendar[
        (calendar < SUSPENSION_START) | (calendar > SUSPENSION_END)
    ]

    bars["_valid_ohlc"] = bars[price_fields].notna().all(axis=1).astype("int8")
    bars["_priority"] = bars["boardid"].map(BOARD_PRIORITY).fillna(999)
    bars = bars.sort_values(
        ["secid", "tradedate", "_valid_ohlc", "_priority", "boardid"],
        ascending=[True, True, False, True, True], kind="mergesort",
    )
    selected = bars.drop_duplicates(["secid", "tradedate"], keep="first")
    close = selected.pivot(
        index="tradedate", columns="secid", values="adjusted_close"
    ).reindex(index=calendar, columns=tickers).sort_index()
    close = close.where(close > 0)

    metadata = {
        "database_path": str(db_path),
        "source_table": TABLE,
        "source_rows_for_pit_tickers": int(len(bars)),
        "price_tickers": int(close.shape[1]),
        "calendar_sessions": int(len(calendar)),
        "calendar_start": str(calendar.min().date()),
        "calendar_end": str(calendar.max().date()),
        "board_policy": "TQBR preferred; EQBR fallback; complete adjusted OHLC required for preference",
        "future_prices_after_top50_exit_included": True,
    }
    return close, calendar, metadata


def build_returns(close: pd.DataFrame, calendar: pd.DatetimeIndex) -> pd.DataFrame:
    close = close.reindex(calendar)
    previous = close.shift(1)
    valid = close.notna() & previous.notna() & close.gt(0) & previous.gt(0)
    values = np.log(close.to_numpy(dtype=np.float64) / previous.to_numpy(dtype=np.float64))
    values[~valid.to_numpy()] = np.nan
    return pd.DataFrame(values, index=calendar, columns=close.columns)


def future_rolling_sum(returns: pd.DataFrame, horizon: int) -> pd.DataFrame:
    # At t, sum exactly t+1 ... t+H; full horizon required.
    return (
        returns.shift(-1).iloc[::-1]
        .rolling(window=horizon, min_periods=horizon)
        .sum()
        .iloc[::-1]
    )


def build_controls(
    returns: pd.DataFrame, membership: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Past-only beta to equal-weight PIT proxy and 60-session realized volatility."""
    market = pd.Series(np.nan, index=returns.index, dtype="float64")
    for date, names in membership.groupby("tradedate", sort=False)["secid"]:
        if date in returns.index:
            tickers = [name for name in names if name in returns.columns]
            if tickers:
                market.loc[date] = returns.loc[date, tickers].mean(skipna=True)

    market_var = market.rolling(60, min_periods=60).var()
    beta = pd.DataFrame(index=returns.index, columns=returns.columns, dtype="float64")
    volatility = returns.rolling(60, min_periods=60).std(ddof=1)
    for ticker in returns.columns:
        beta[ticker] = (
            returns[ticker].rolling(60, min_periods=60).cov(market)
            / market_var.replace(0, np.nan)
        )
    return beta, volatility


def hac_mean(values: np.ndarray, max_lag: int) -> dict:
    """Newey-West inference for a time-series mean without compressing missing dates."""
    x = np.asarray(values, dtype=np.float64)
    valid = np.isfinite(x)
    n = int(valid.sum())
    if n < 30:
        return {"n": n, "mean": float(np.nanmean(x)) if n else np.nan,
                "se": np.nan, "t_stat": np.nan, "p_value": np.nan}
    mean = float(np.nanmean(x))
    residual = x - mean
    long_run = float(np.nanmean(np.square(residual[valid])))
    lag_limit = min(int(max_lag), len(x) - 1)
    for lag in range(1, lag_limit + 1):
        pair = np.isfinite(residual[lag:]) & np.isfinite(residual[:-lag])
        if pair.any():
            covariance = float(np.mean(residual[lag:][pair] * residual[:-lag][pair]))
            long_run += 2.0 * (1.0 - lag / (lag_limit + 1.0)) * covariance
    se = float(np.sqrt(max(long_run, 0.0) / n))
    if not np.isfinite(se) or se <= 0:
        return {"n": n, "mean": mean, "se": se, "t_stat": np.nan, "p_value": np.nan}
    statistic = mean / se
    return {"n": n, "mean": mean, "se": se, "t_stat": statistic,
            "p_value": float(2.0 * norm.sf(abs(statistic)))}


def block_bootstrap_ci(
    values: np.ndarray, block_length: int, reps: int, rng: np.random.Generator
) -> tuple[float, float]:
    x = np.asarray(values, dtype=np.float64)
    n_total = len(x)
    if np.isfinite(x).sum() < 100 or n_total < 100 or reps <= 0:
        return np.nan, np.nan
    block = max(1, min(int(block_length), n_total))
    estimates = np.empty(reps, dtype=np.float64)
    blocks_needed = int(np.ceil(n_total / block))
    offsets = np.arange(block)
    for b in range(reps):
        starts = rng.integers(0, n_total, size=blocks_needed)
        indices = np.concatenate([(start + offsets) % n_total for start in starts])[:n_total]
        sample = x[indices]
        estimates[b] = np.nanmean(sample) if np.isfinite(sample).any() else np.nan
    estimates = estimates[np.isfinite(estimates)]
    if len(estimates) < max(50, reps // 2):
        return np.nan, np.nan
    return float(np.quantile(estimates, 0.025)), float(np.quantile(estimates, 0.975))


def benjamini_hochberg(values: pd.Series) -> pd.Series:
    p = pd.to_numeric(values, errors="coerce")
    result = pd.Series(np.nan, index=p.index, dtype="float64")
    valid = p.dropna()
    if valid.empty:
        return result
    ordered = valid.sort_values()
    m = len(ordered)
    raw = ordered.to_numpy() * m / np.arange(1, m + 1)
    adjusted = np.minimum.accumulate(raw[::-1])[::-1]
    result.loc[ordered.index] = np.minimum(adjusted, 1.0)
    return result


def quintile_labels(scores: np.ndarray, secids: np.ndarray) -> np.ndarray:
    order = np.lexsort((secids.astype(str), scores))
    labels = np.empty(len(scores), dtype=np.int8)
    labels[order] = np.minimum(np.arange(len(scores)) * 5 // len(scores) + 1, 5)
    return labels


def date_cross_section(
    date: pd.Timestamp, cohort: pd.DataFrame, window: int, horizon: int,
    past: pd.DataFrame, future: pd.DataFrame, beta: pd.DataFrame,
    volatility: pd.DataFrame,
) -> tuple[dict, list[dict], dict]:
    if cohort.empty or date not in past.index:
        return {}, [], {}
    names_all = cohort["secid"].astype(str).tolist()
    names_all = [name for name in names_all if name in past.columns]
    if not names_all:
        return {}, [], {}
    cohort = cohort.set_index("secid").reindex(names_all)
    signal = past.loc[date, names_all].astype(float)
    signal = signal.replace([np.inf, -np.inf], np.nan).dropna().sort_index()
    if signal.empty:
        return {}, [], {}
    names = signal.index.to_numpy(dtype=str)
    scores = signal.to_numpy(dtype=np.float64)
    n_signal = len(scores)
    future_values = future.loc[date, names].astype(float).replace([np.inf, -np.inf], np.nan)
    matched = future_values.notna()
    n_matched = int(matched.sum())
    coverage = n_matched / n_signal

    ic = np.nan
    pearson_ic = np.nan
    if n_signal >= MIN_IC_COHORT and n_matched >= MIN_IC_COHORT:
        matched_scores = scores[matched.to_numpy()]
        matched_future = future_values[matched].to_numpy()
        value = spearmanr(matched_scores, matched_future).statistic
        ic = float(value) if np.isfinite(value) else np.nan
        if np.std(matched_scores) > 0 and np.std(matched_future) > 0:
            pearson_ic = float(np.corrcoef(matched_scores, matched_future)[0, 1])

    qrows: list[dict] = []
    spread = np.nan
    if n_signal >= MIN_QUINTILE_COHORT:
        labels = quintile_labels(scores, names)
        median_future = float(future_values[matched].median()) if n_matched else np.nan
        relative_future = future_values - median_future
        for q in range(1, 6):
            selected = labels == q
            observed = selected & matched.to_numpy()
            values = relative_future.to_numpy(dtype=np.float64)[observed]
            qrows.append({
                "tradedate": date, "formation_window": window,
                "future_horizon": horizon, "quintile": f"Q{q}",
                "n_signal": int(selected.sum()), "n_future": int(observed.sum()),
                "mean_future_relative_return": float(np.mean(values)) if len(values) else np.nan,
                "median_future_relative_return": float(np.median(values)) if len(values) else np.nan,
            })
        q1 = next((r["mean_future_relative_return"] for r in qrows if r["quintile"] == "Q1"), np.nan)
        q5 = next((r["mean_future_relative_return"] for r in qrows if r["quintile"] == "Q5"), np.nan)
        if np.isfinite(q1) and np.isfinite(q5):
            spread = q5 - q1

    daily = {
        "tradedate": date, "formation_window": window, "future_horizon": horizon,
        "n_signal": n_signal, "n_matched": n_matched,
        "future_coverage": coverage, "rank_ic": ic, "pearson_ic": pearson_ic,
        "quintile_q5_q1_spread": spread,
    }

    # Stage B controls: beta60, realized volatility60, and log trailing VALUE.
    control = {}
    if n_signal >= MIN_CONTROL_COHORT and n_matched >= MIN_CONTROL_COHORT:
        future_relative = future_values - float(future_values[matched].median())
        pct_rank = pd.Series(scores, index=names).rank(method="average", pct=True)
        beta_values = beta.loc[date, names].to_numpy(dtype=np.float64)
        vol_values = volatility.loc[date, names].to_numpy(dtype=np.float64)
        value_values = np.log(
            pd.to_numeric(cohort.reindex(names)["value_60d"], errors="coerce").to_numpy(dtype=np.float64)
        )
        matrix = np.column_stack([pct_rank.to_numpy(), beta_values, vol_values, value_values])
        target = future_relative.to_numpy(dtype=np.float64)
        valid = np.isfinite(target) & np.isfinite(matrix).all(axis=1)
        if int(valid.sum()) >= MIN_CONTROL_COHORT:
            x = matrix[valid]
            y = target[valid]
            means, stds = x.mean(axis=0), x.std(axis=0, ddof=0)
            keep = stds > 1e-12
            if keep[0]:
                scaled = (x[:, keep] - means[keep]) / stds[keep]
                design = np.column_stack([np.ones(len(scaled)), scaled])
                if len(y) > design.shape[1] + 5:
                    coefficients, _, _, _ = np.linalg.lstsq(design, y, rcond=None)
                    residual = y - design @ coefficients
                    total = float(np.sum((y - y.mean()) ** 2))
                    control = {
                        "controlled_signal_coefficient": float(coefficients[1]),
                        "controlled_r2": 1.0 - float(np.sum(residual ** 2)) / total if total > 0 else np.nan,
                        "controlled_n": int(len(y)),
                    }
    return daily, qrows, control


def summarize_metric(
    sample: pd.DataFrame, metric: str, window: int, horizon: int,
    bootstrap_reps: int, rng: np.random.Generator,
) -> dict:
    sample = sample.sort_values("tradedate")
    values = sample[metric].to_numpy(dtype=np.float64)
    lag = max(window, horizon) - 1
    stats = hac_mean(values, lag)
    ci = block_bootstrap_ci(values, lag + 1, bootstrap_reps, rng)
    finite = values[np.isfinite(values)]
    return {
        "formation_window": window, "future_horizon": horizon, "metric": metric,
        **stats,
        "median": float(np.median(finite)) if len(finite) else np.nan,
        "std": float(np.std(finite, ddof=1)) if len(finite) > 1 else np.nan,
        "positive_share": float(np.mean(finite > 0)) if len(finite) else np.nan,
        "hac_lag": lag, "bootstrap_block_length": lag + 1,
        "bootstrap_ci_95_low": ci[0], "bootstrap_ci_95_high": ci[1],
    }


def main() -> None:
    args = parse_args()
    if args.bootstrap_reps < 0:
        raise ValueError("--bootstrap-reps must be non-negative.")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.docs_dir.mkdir(parents=True, exist_ok=True)

    membership = load_membership(args.membership)
    tickers = sorted(membership["secid"].unique().tolist())
    close, calendar, source_meta = load_full_price_history(args.db, tickers)
    missing_dates = pd.DatetimeIndex(membership["tradedate"].unique()).difference(calendar)
    if len(missing_dates):
        raise RuntimeError("Membership dates absent from source calendar: "
                           + ", ".join(str(x.date()) for x in missing_dates[:10]))

    returns = build_returns(close, calendar)
    past_sums = {w: returns.rolling(w, min_periods=w).sum() for w in WINDOWS}
    future_sums = {h: future_rolling_sum(returns, h) for h in HORIZONS}
    beta, volatility = build_controls(returns, membership)

    cohorts = {date: group.copy() for date, group in membership.groupby("tradedate", sort=True)}
    daily_rows: list[dict] = []
    quintile_rows: list[dict] = []
    control_rows: list[dict] = []

    analysis_calendar = calendar[calendar >= membership["tradedate"].min()]
    for window in WINDOWS:
        for horizon in HORIZONS:
            for date in analysis_calendar:
                cohort = cohorts.get(date, membership.iloc[0:0].copy())
                daily, qrows, control = date_cross_section(
                    date, cohort, window, horizon, past_sums[window],
                    future_sums[horizon], beta, volatility,
                )
                if not daily:
                    daily = {
                        "tradedate": date, "formation_window": window,
                        "future_horizon": horizon, "n_signal": 0, "n_matched": 0,
                        "future_coverage": np.nan, "rank_ic": np.nan, "pearson_ic": np.nan,
                        "quintile_q5_q1_spread": np.nan,
                    }
                daily_rows.append(daily)
                quintile_rows.extend(qrows)
                control_rows.append({
                    "tradedate": date, "formation_window": window,
                    "future_horizon": horizon,
                    "controlled_signal_coefficient": control.get("controlled_signal_coefficient", np.nan),
                    "controlled_r2": control.get("controlled_r2", np.nan),
                    "controlled_n": control.get("controlled_n", np.nan),
                })

    daily_frame = pd.DataFrame(daily_rows)
    quintile_frame = pd.DataFrame(quintile_rows)
    control_frame = pd.DataFrame(control_rows)
    rng = np.random.default_rng(RANDOM_SEED)

    summary_rows = []
    for (window, horizon), sample in daily_frame.groupby(
        ["formation_window", "future_horizon"], sort=True
    ):
        for metric in ("rank_ic", "quintile_q5_q1_spread"):
            summary_rows.append(summarize_metric(
                sample, metric, int(window), int(horizon), args.bootstrap_reps, rng
            ))
    summary = pd.DataFrame(summary_rows)
    summary["q_value"] = np.nan
    for _, indices in summary.groupby("metric").groups.items():
        summary.loc[indices, "q_value"] = benjamini_hochberg(
            summary.loc[indices, "p_value"]
        ).to_numpy()

    period_rows = []
    for period, start, end in PERIODS:
        subset = daily_frame.loc[
            daily_frame["tradedate"].between(pd.Timestamp(start), pd.Timestamp(end))
        ]
        for (window, horizon), sample in subset.groupby(
            ["formation_window", "future_horizon"], sort=True
        ):
            for metric in ("rank_ic", "quintile_q5_q1_spread"):
                stats = hac_mean(
                    sample.sort_values("tradedate")[metric].to_numpy(dtype=np.float64),
                    max(int(window), int(horizon)) - 1,
                )
                period_rows.append({
                    "period": period, "formation_window": int(window),
                    "future_horizon": int(horizon), "metric": metric, **stats,
                })
    period_summary = pd.DataFrame(period_rows)

    # Descriptive quintile summaries and monotonicity diagnostics; not additional confirmatory tests.
    if not quintile_frame.empty:
        quintile_summary = (
            quintile_frame.groupby(
                ["formation_window", "future_horizon", "quintile"], as_index=False
            )["mean_future_relative_return"]
            .agg(
                n_dates="count", mean="mean", median="median", std="std",
                positive_share=lambda x: float((x > 0).mean()),
            )
        )
        trend_rows = []
        for (window, horizon), sample in quintile_frame.groupby(
            ["formation_window", "future_horizon"], sort=True
        ):
            wide = sample.pivot(
                index="tradedate", columns="quintile", values="mean_future_relative_return"
            ).reindex(columns=["Q1", "Q2", "Q3", "Q4", "Q5"])
            for date, row in wide.iterrows():
                values = row.to_numpy(dtype=np.float64)
                valid = np.isfinite(values)
                rho = np.nan
                if int(valid.sum()) >= 3:
                    candidate = spearmanr(np.arange(1, 6)[valid], values[valid]).statistic
                    rho = float(candidate) if np.isfinite(candidate) else np.nan
                trend_rows.append({
                    "tradedate": date, "formation_window": int(window),
                    "future_horizon": int(horizon), "quintile_monotonicity_spearman": rho,
                })
        trend_daily = pd.DataFrame(trend_rows)
        monotonicity_summary = (
            trend_daily.groupby(["formation_window", "future_horizon"], as_index=False)
            ["quintile_monotonicity_spearman"]
            .agg(
                n_dates="count", mean="mean", median="median", std="std",
                positive_share=lambda x: float((x > 0).mean()),
            )
        )
    else:
        quintile_summary = pd.DataFrame()
        monotonicity_summary = pd.DataFrame()

    pearson_rows = []
    for (window, horizon), sample in daily_frame.groupby(
        ["formation_window", "future_horizon"], sort=True
    ):
        values = sample["pearson_ic"].to_numpy(dtype=np.float64)
        finite = values[np.isfinite(values)]
        pearson_rows.append({
            "formation_window": int(window), "future_horizon": int(horizon),
            "n_dates": int(len(finite)),
            "mean_pearson_ic": float(np.mean(finite)) if len(finite) else np.nan,
            "median_pearson_ic": float(np.median(finite)) if len(finite) else np.nan,
            "std_pearson_ic": float(np.std(finite, ddof=1)) if len(finite) > 1 else np.nan,
            "positive_share": float(np.mean(finite > 0)) if len(finite) else np.nan,
        })
    pearson_summary = pd.DataFrame(pearson_rows)

    # Predeclared sensitivity: retain only dates with at least 20 signal and outcome observations.
    strict_rows = []
    for (window, horizon), sample in daily_frame.groupby(
        ["formation_window", "future_horizon"], sort=True
    ):
        strict = sample.copy()
        eligible_dates = (
            (strict["n_signal"] >= 20) & (strict["n_matched"] >= 20)
        )
        for metric in ("rank_ic", "quintile_q5_q1_spread"):
            strict_metric = strict.copy()
            strict_metric.loc[~eligible_dates, metric] = np.nan
            strict_rows.append(summarize_metric(
                strict_metric, metric, int(window), int(horizon), args.bootstrap_reps, rng
            ))
    strict_summary = pd.DataFrame(strict_rows)
    strict_summary["q_value"] = np.nan
    for _, indices in strict_summary.groupby("metric").groups.items():
        strict_summary.loc[indices, "q_value"] = benjamini_hochberg(
            strict_summary.loc[indices, "p_value"]
        ).to_numpy()

    control_summary_rows = []
    for (window, horizon), sample in control_frame.groupby(
        ["formation_window", "future_horizon"], sort=True
    ):
        stats = hac_mean(
            sample.sort_values("tradedate")["controlled_signal_coefficient"].to_numpy(dtype=np.float64),
            max(int(window), int(horizon)) - 1,
        )
        control_summary_rows.append({
            "formation_window": int(window), "future_horizon": int(horizon),
            "metric": "controlled_signal_coefficient", **stats,
        })
    control_summary = pd.DataFrame(control_summary_rows)
    if not control_summary.empty:
        control_summary["q_value"] = benjamini_hochberg(
            control_summary["p_value"]
        ).to_numpy()

    coverage = (
        daily_frame.groupby(["formation_window", "future_horizon"], as_index=False)
        .agg(
            dates=("tradedate", "nunique"),
            mean_signal_cohort=("n_signal", "mean"),
            mean_matched=("n_matched", "mean"),
            mean_future_coverage=("future_coverage", "mean"),
            valid_ic_dates=("rank_ic", "count"),
            valid_pearson_dates=("pearson_ic", "count"),
            valid_quintile_spread_dates=("quintile_q5_q1_spread", "count"),
        )
    )

    daily_frame.to_csv(args.output_dir / "daily_statistics.csv", index=False)
    quintile_frame.to_csv(args.output_dir / "daily_quintiles.csv", index=False)
    control_frame.to_csv(args.output_dir / "daily_controlled_regressions.csv", index=False)
    summary.to_csv(args.docs_dir / "full_sample_summary.csv", index=False)
    period_summary.to_csv(args.docs_dir / "period_summary.csv", index=False)
    quintile_summary.to_csv(args.docs_dir / "quintile_summary.csv", index=False)
    monotonicity_summary.to_csv(args.docs_dir / "quintile_monotonicity_summary.csv", index=False)
    pearson_summary.to_csv(args.docs_dir / "pearson_diagnostic_summary.csv", index=False)
    strict_summary.to_csv(args.docs_dir / "min20_sensitivity_summary.csv", index=False)
    control_summary.to_csv(args.docs_dir / "controlled_regression_summary.csv", index=False)
    coverage.to_csv(args.docs_dir / "coverage_summary.csv", index=False)

    metadata = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "hypothesis": "DM-001",
        "membership_rows": int(len(membership)),
        "membership_dates": int(membership["tradedate"].nunique()),
        "membership_tickers": int(membership["secid"].nunique()),
        "formation_windows": list(WINDOWS),
        "future_horizons": list(HORIZONS),
        "primary_tests": "12 daily Rank IC series and 12 daily Q5-Q1 spread series",
        "multiple_testing": "Benjamini-Hochberg FDR 5%, separately within the two families of 12 tests",
        "minimum_cohort": {
            "rank_ic": MIN_IC_COHORT,
            "quintiles": MIN_QUINTILE_COHORT,
            "controlled_regression": MIN_CONTROL_COHORT,
        },
        "return_definition": "Adjacent source-calendar-session log adjusted-close returns; both endpoint bars required; no fill or gap bridging.",
        "formation_definition": "L consecutive valid returns ending at t.",
        "future_definition": "H consecutive valid returns from t+1 through t+H.",
        "pit_rule": "Eligibility and quintile assignment use membership at t only; future membership is never consulted.",
        "future_price_policy": "Full adjusted history for PIT tickers is loaded, including observations after TOP50 exit.",
        "future_missingness": "Missing future outcomes remain missing; cohort and outcome coverage are reported.",
        "quintile_policy": "Stable near-equal groups assigned from the full signal-valid PIT cohort before checking future availability.",
        "future_relative_return": "Future return minus median available future return within the same formation-date PIT cohort.",
        "hac": "Newey-West mean-series inference with lag max(L,H)-1; missing calendar dates are not compressed.",
        "bootstrap": {
            "method": "Circular moving-block bootstrap over calendar dates",
            "repetitions": int(args.bootstrap_reps),
            "seed": RANDOM_SEED,
            "interval": "Percentile 95% confidence interval",
        },
        "controls": {
            "included": [
                "60-session beta to equal-weight PIT TOP50 return proxy",
                "60-session realized volatility",
                "log PIT trailing 60-session VALUE",
            ],
            "not_included": [
                "PIT sector: no historical classification source specified",
                "Market capitalization: no point-in-time source specified",
            ],
            "method": "Date-wise cross-sectional OLS; daily signal coefficients summarized with HAC",
        },
        "periods": [{"name": n, "start": s, "end": e} for n, s, e in PERIODS],
        "source": source_meta,
        "outputs": {
            "machine": [
                "daily_statistics.csv", "daily_quintiles.csv",
                "daily_controlled_regressions.csv", "run_metadata.json",
            ],
            "research": [
                "full_sample_summary.csv", "period_summary.csv",
                "controlled_regression_summary.csv", "coverage_summary.csv",
                "min20_sensitivity_summary.csv", "quintile_summary.csv",
                "quintile_monotonicity_summary.csv", "pearson_diagnostic_summary.csv",
                "DM001_RESEARCH_REPORT.md",
            ],
        },
    }
    (args.output_dir / "run_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )

    report = [
        "# DM-001 — Relative-return persistence",
        "",
        "## Статус",
        "Код реализует согласованный статистический дизайн. Фактические результаты появятся только после локального запуска.",
        "",
        "## Методика",
        "- PIT eligibility определяется составом TOP50 на дату формирования.",
        "- Для будущих результатов используется полная история инструмента, включая период после выхода из TOP50.",
        "- Прошлые и будущие доходности требуют непрерывных последовательностей соседних торговых сессий; пропуски не заполняются.",
        "- Основные показатели: ежедневный Spearman Rank IC и разница будущей относительной доходности Q5–Q1.",
        "- Множественные проверки: Benjamini–Hochberg FDR 5% отдельно для двух семейств из 12 комбинаций.",
        "- Временная зависимость учитывается HAC/Newey–West с лагом max(L,H)-1 и круговым блочным bootstrap.",
        "- Контрольные регрессии используют доступные на дату формирования beta60, volatility60 и trailing VALUE.",
        "",
        "## Результаты",
        "Полная выборка: full_sample_summary.csv.",
        "Временные периоды: period_summary.csv.",
        "Средние будущие относительные результаты по квинтилям: quintile_summary.csv.",
        "Монотонность квинтильного профиля: quintile_monotonicity_summary.csv.",
        "Pearson IC приведён как диагностическая, не подтверждающая метрика: pearson_diagnostic_summary.csv.",
        "Чувствительность при размере когорты не менее 20: min20_sensitivity_summary.csv.",
        "Контроль факторов: controlled_regression_summary.csv.",
        "Покрытие: coverage_summary.csv.",
        "",
        "## Ограничения",
        "- Статистическая поддержка не означает экономическую эффективность или готовность модели.",
        "- Q5–Q1 является групповой статистикой, а не портфельным бэктестом.",
        "- Результаты условны относительно PIT TOP50, сформированного по trailing VALUE.",
        "- Исторические PIT-сектор и рыночная капитализация не включены из-за отсутствия заданного источника.",
        "- Периодные подвыборки диагностические и не используются для выбора победившей комбинации.",
        "",
    ]
    (args.docs_dir / "DM001_RESEARCH_REPORT.md").write_text(
        "\n".join(report), encoding="utf-8"
    )

    print("DM-001 research calculation completed.")
    print(f"Membership rows: {len(membership):,}")
    print(f"Return matrix: {returns.shape[0]:,} sessions x {returns.shape[1]:,} tickers")
    print(f"Daily statistic rows: {len(daily_frame):,}")
    print(f"Machine outputs: {args.output_dir}")
    print(f"Research outputs: {args.docs_dir}")


if __name__ == "__main__":
    main()
