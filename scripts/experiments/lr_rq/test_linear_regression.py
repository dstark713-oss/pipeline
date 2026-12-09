"""PIT TOP50 test of log-price linear-regression slope and R-squared.

Uses the project's canonical PIT membership and adjusted-price loader:
- data/processed/top50/top50_membership.parquet
- data/processed/moex_daily_adjusted.sqlite / adjusted_daily_bars
- adjusted_close, TQBR preferred with EQBR fallback, no forward-fill
- historical membership is fixed at each formation date; future prices are
  loaded for those historical constituents to calculate forward outcomes.

Outputs are local only (data/interim/lr_rq). This experiment does not register
the indicator as a production tool and does not alter source data.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.experiments.rs_rv_sizing.data import (  # noqa: E402
    load_adjusted_prices,
    load_membership,
)

WINDOWS = (20, 60, 120, 240)
HORIZONS = (5, 20, 60)
PRIMARY_WINDOW = 60
PRIMARY_HORIZON = 20
R2_GATE = 0.50
MIN_FORWARD_COVERAGE = 0.80


def parse_args():
    parser = argparse.ArgumentParser(
        description="Test linear-regression slope and R² on historical PIT TOP50."
    )
    parser.add_argument("--db", type=Path, default=ROOT / "data/processed/moex_daily_adjusted.sqlite")
    parser.add_argument("--membership", type=Path, default=ROOT / "data/processed/top50/top50_membership.parquet")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data/interim/lr_rq")
    parser.add_argument("--min-forward-coverage", type=float, default=MIN_FORWARD_COVERAGE)
    return parser.parse_args()


def hac_mean_tstat(values: pd.Series, max_lag: int) -> tuple[float, float, int]:
    """Newey-West t-statistic for the mean of an ordered daily series."""
    x = pd.to_numeric(values, errors="coerce").to_numpy(dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < max(10, max_lag + 2):
        return np.nan, np.nan, n

    centered = x - x.mean()
    long_run_var = float(np.dot(centered, centered) / n)
    lag_limit = min(max_lag, n - 1)
    for lag in range(1, lag_limit + 1):
        weight = 1.0 - lag / (lag_limit + 1.0)
        gamma = float(np.dot(centered[lag:], centered[:-lag]) / n)
        long_run_var += 2.0 * weight * gamma

    if not np.isfinite(long_run_var) or long_run_var <= 0:
        return float(x.mean()), np.nan, n
    se = np.sqrt(long_run_var / n)
    return float(x.mean()), float(x.mean() / se), n


def build_observations(
    membership: pd.DataFrame,
    prices: pd.DataFrame,
    calendar: pd.DatetimeIndex,
) -> pd.DataFrame:
    """One row per historical PIT member/date with strict price windows."""
    date_pos = {pd.Timestamp(d): i for i, d in enumerate(calendar)}
    rows: list[dict] = []

    # Iterate only over actual PIT membership rows, not the full ticker/date
    # Cartesian product. Price history itself comes from the adjusted DB.
    for ticker, cohort in membership.groupby("secid", sort=False):
        if ticker not in prices.columns:
            continue
        series = pd.to_numeric(prices[ticker], errors="coerce").to_numpy(dtype=float)
        member_positions = [
            date_pos[pd.Timestamp(d)]
            for d in cohort["tradedate"]
            if pd.Timestamp(d) in date_pos
        ]
        for pos in member_positions:
            current = series[pos]
            if not np.isfinite(current) or current <= 0:
                continue
            row = {"date": pd.Timestamp(calendar[pos]), "secid": ticker}
            for window in WINDOWS:
                start = pos - window + 1
                if start < 0:
                    row[f"slope_{window}"] = np.nan
                    row[f"r2_{window}"] = np.nan
                    continue
                sample = series[start : pos + 1]
                if len(sample) != window or not np.isfinite(sample).all() or (sample <= 0).any():
                    row[f"slope_{window}"] = np.nan
                    row[f"r2_{window}"] = np.nan
                    continue

                y = np.log(sample)
                x = np.arange(window, dtype=float)
                xc = x - x.mean()
                yc = y - y.mean()
                sxx = float(np.dot(xc, xc))
                slope = float(np.dot(xc, yc) / sxx)
                fitted_centered = slope * xc
                sst = float(np.dot(yc, yc))
                sse = float(np.dot(yc - fitted_centered, yc - fitted_centered))
                r2 = 1.0 - sse / sst if sst > 0 else np.nan
                row[f"slope_{window}"] = slope
                row[f"r2_{window}"] = float(np.clip(r2, 0.0, 1.0)) if np.isfinite(r2) else np.nan

            for horizon in HORIZONS:
                end_pos = pos + horizon
                if end_pos >= len(calendar):
                    row[f"fwd_{horizon}"] = np.nan
                    continue
                endpoint = series[end_pos]
                row[f"fwd_{horizon}"] = (
                    endpoint / current - 1.0
                    if np.isfinite(endpoint) and endpoint > 0
                    else np.nan
                )
            rows.append(row)

    frame = pd.DataFrame(rows)
    if frame.empty:
        raise RuntimeError("No PIT observations with valid formation-date prices.")
    return frame.sort_values(["date", "secid"]).reset_index(drop=True)


def daily_metrics(observations: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for window in WINDOWS:
        slope_col = f"slope_{window}"
        r2_col = f"r2_{window}"
        for horizon in HORIZONS:
            target_col = f"fwd_{horizon}"
            for date, day in observations.groupby("date", sort=True):
                valid = day[[slope_col, r2_col, target_col]].replace([np.inf, -np.inf], np.nan).dropna(subset=[slope_col, target_col])
                if len(valid) < 10:
                    continue

                slope = valid[slope_col]
                target = valid[target_col]
                ic = slope.rank(method="average").corr(target.rank(method="average"))
                order = slope.sort_values(kind="mergesort")
                q = max(1, int(np.ceil(len(valid) * 0.20)))
                bottom_names = order.index[:q]
                top_names = order.index[-q:]
                top_mean = float(valid.loc[top_names, target_col].mean())
                bottom_mean = float(valid.loc[bottom_names, target_col].mean())
                positive = valid[slope_col] > 0
                positive_mean = float(valid.loc[positive, target_col].mean()) if positive.any() else np.nan

                gated = positive & (valid[r2_col] >= R2_GATE)
                gated_mean = float(valid.loc[gated, target_col].mean()) if gated.any() else np.nan

                rows.append({
                    "date": date,
                    "window": window,
                    "horizon": horizon,
                    "n": len(valid),
                    "ic_spearman": float(ic) if pd.notna(ic) else np.nan,
                    "top_q_return": top_mean,
                    "bottom_q_return": bottom_mean,
                    "top_bottom_spread": top_mean - bottom_mean,
                    "positive_slope_n": int(positive.sum()),
                    "positive_slope_return": positive_mean,
                    "positive_slope_r2_gate_n": int(gated.sum()),
                    "positive_slope_r2_gate_return": gated_mean,
                })
    return pd.DataFrame(rows)


def summarize(daily: pd.DataFrame, observations: pd.DataFrame, min_coverage: float) -> pd.DataFrame:
    rows = []
    for (window, horizon), group in daily.groupby(["window", "horizon"], sort=True):
        group = group.sort_values("date")
        for metric, lag in (
            ("ic_spearman", horizon - 1),
            ("top_bottom_spread", horizon - 1),
            ("positive_slope_return", horizon - 1),
            ("positive_slope_r2_gate_return", horizon - 1),
        ):
            mean, tstat, n_days = hac_mean_tstat(group[metric], lag)
            rows.append({
                "window": int(window),
                "horizon": int(horizon),
                "metric": metric,
                "mean_daily": mean,
                "hac_tstat": tstat,
                "n_days": n_days,
                "median_daily_n": float(group["n"].median()),
            })

    # Forward-label coverage by horizon is explicit: PIT membership rows are
    # the denominator, so post-exit observations are not silently discarded.
    for horizon in HORIZONS:
        col = f"fwd_{horizon}"
        valid_share = float(observations[col].notna().mean())
        if valid_share < min_coverage:
            rows.append({
                "window": np.nan,
                "horizon": horizon,
                "metric": "FORWARD_COVERAGE_WARNING",
                "mean_daily": valid_share,
                "hac_tstat": np.nan,
                "n_days": int(observations.loc[observations[col].notna(), "date"].nunique()),
                "median_daily_n": np.nan,
            })
    return pd.DataFrame(rows)


def main():
    args = parse_args()
    if not 0 < args.min_forward_coverage <= 1:
        raise ValueError("--min-forward-coverage must be in (0, 1].")
    args.output_dir.mkdir(parents=True, exist_ok=True)

    print("[1/4] Loading PIT TOP50 membership and canonical adjusted prices.", flush=True)
    membership = load_membership(args.membership)
    tickers = sorted(membership["secid"].unique().tolist())
    query_end = pd.Timestamp(membership["tradedate"].max()) + pd.Timedelta(days=180)
    prices, calendar = load_adjusted_prices(args.db, tickers, query_end)

    print(
        f"membership rows={len(membership):,}; dates={membership.tradedate.nunique():,}; "
        f"tickers={len(tickers):,}; market sessions={len(calendar):,}; "
        f"price range={calendar.min().date()}..{calendar.max().date()}",
        flush=True,
    )

    print("[2/4] Calculating OLS log-price slope and R² for PIT observations.", flush=True)
    observations = build_observations(membership, prices, calendar)
    print(f"observations={len(observations):,}", flush=True)

    print("[3/4] Evaluating forward returns and daily cross-sectional metrics.", flush=True)
    daily = daily_metrics(observations)
    summary = summarize(daily, observations, args.min_forward_coverage)

    observations_path = args.output_dir / "lr_rq_observations.parquet"
    daily_path = args.output_dir / "lr_rq_daily_metrics.csv"
    summary_path = args.output_dir / "lr_rq_summary.csv"
    metadata_path = args.output_dir / "lr_rq_metadata.json"

    observations.to_parquet(observations_path, index=False)
    daily.to_csv(daily_path, index=False, encoding="utf-8-sig")
    summary.to_csv(summary_path, index=False, encoding="utf-8-sig")

    metadata = {
        "experiment": "pit_top50_linear_regression_slope_r2",
        "membership_path": str(args.membership),
        "adjusted_database": str(args.db),
        "price_basis": "adjusted_close",
        "membership_rows": int(len(membership)),
        "membership_dates": int(membership.tradedate.nunique()),
        "unique_securities": int(len(tickers)),
        "calendar_sessions": int(len(calendar)),
        "first_date": str(membership.tradedate.min().date()),
        "last_membership_date": str(membership.tradedate.max().date()),
        "windows": list(WINDOWS),
        "forward_horizons": list(HORIZONS),
        "primary_pair": {"window": PRIMARY_WINDOW, "horizon": PRIMARY_HORIZON},
        "r2_gate": R2_GATE,
        "min_forward_coverage": args.min_forward_coverage,
        "forward_coverage": {
            str(h): float(observations[f"fwd_{h}"].notna().mean())
            for h in HORIZONS
        },
        "method": {
            "slope": "OLS slope of log(adjusted_close) against 0..window-1 market sessions; positive means upward trend",
            "r2": "in-sample OLS goodness-of-fit; tested as a fixed >=0.50 filter, not optimized",
            "forward_return": "adjusted_close[t+h]/adjusted_close[t]-1 on source market calendar",
            "cohort": "PIT TOP50 membership fixed on each formation date",
            "missing_prices": "not forward-filled; incomplete regression windows and missing endpoints excluded",
            "board_policy": "canonical rs_rv_sizing.load_adjusted_prices: TQBR preferred, EQBR fallback, valid OHLC row preferred",
            "corporate_actions": "adjusted_daily_bars.adjusted_close from the approved corporate-action adjusted database",
        },
        "limitations": [
            "Adjusted close is not guaranteed to be a dividend-reinvested total-return series.",
            "PIT membership cohort is held fixed for forward labels; tickers leaving TOP50 remain eligible for their forward endpoint.",
            "Forward coverage is reported against all PIT membership rows; coverage warnings are not silently ignored.",
            "Daily cross-sectional metrics require at least 10 valid observations.",
            "Overlapping forward horizons use Newey-West/HAC t-statistics with lag H-1.",
            "This is indicator validation, not a portfolio backtest or a production signal.",
        ],
        "outputs": {
            "observations": str(observations_path),
            "daily_metrics": str(daily_path),
            "summary": str(summary_path),
        },
    }
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    print("[4/4] Complete. Outputs are local; no research-stage artifacts are committed.", flush=True)
    print(f"Summary: {summary_path}", flush=True)
    print(f"Daily metrics: {daily_path}", flush=True)
    print(f"Observations: {observations_path}", flush=True)


if __name__ == "__main__":
    main()
