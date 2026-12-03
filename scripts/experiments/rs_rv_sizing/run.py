from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .config import (
    BOOTSTRAP_BLOCKS, BOOTSTRAP_REPS, DEFAULT_DB, DEFAULT_MEMBERSHIP,
    DEFAULT_OUTPUT, DEFAULT_REPORT, RANDOM_PERMUTATIONS, RANDOM_SEED,
    REBALANCE_INTERVAL, RV_WEIGHTS,
)
from .data import build_adjacent_log_returns, load_adjusted_prices, load_membership, mark_portfolio_returns
from .inference import circular_block_bootstrap, hac_mean, paired_risk_bootstrap
from .portfolio import calculate_metrics, run_random_control, simulate_portfolio
from .signals import build_rebalance_signals, fixed_rebalance_dates


def parse_args():
    parser = argparse.ArgumentParser(description="Layer 2: incremental RV60 sizing on frozen RS TOP10.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--membership", type=Path, default=DEFAULT_MEMBERSHIP)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report-dir", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--random-permutations", type=int, default=RANDOM_PERMUTATIONS)
    parser.add_argument("--bootstrap-reps", type=int, default=BOOTSTRAP_REPS)
    parser.add_argument("--seed", type=int, default=RANDOM_SEED)
    return parser.parse_args()


def _paired_inference(a: pd.DataFrame, b: pd.DataFrame, reps: int, seed: int) -> dict:
    paired = a["portfolio_return"].to_numpy(float) - b["portfolio_return"].to_numpy(float)
    hac = hac_mean(paired, lag=59)
    result = {
        "mean_daily_return_difference_A_minus_B": hac["mean"],
        "hac_n": hac["n"],
        "hac_lag": 59,
        "hac_se": hac["se"],
        "hac_p_value": hac["p_value"],
    }
    for block in BOOTSTRAP_BLOCKS:
        low, high = circular_block_bootstrap(paired, reps, block, seed + block)
        vol_low, vol_high = paired_risk_bootstrap(
            a["portfolio_return"].to_numpy(float),
            b["portfolio_return"].to_numpy(float),
            reps, block, seed + 10_000 + block,
        )
        result[f"mean_diff_bootstrap_{block}_low"] = low
        result[f"mean_diff_bootstrap_{block}_high"] = high
        result[f"vol_diff_B_minus_A_bootstrap_{block}_low"] = vol_low
        result[f"vol_diff_B_minus_A_bootstrap_{block}_high"] = vol_high
    return result


def main():
    args = parse_args()
    if args.random_permutations < 50:
        raise ValueError("Use at least 50 random-assignment permutations.")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.report_dir.mkdir(parents=True, exist_ok=True)

    print("Layer 2 [1/7]: loading PIT membership...", flush=True)
    membership = load_membership(args.membership)
    tickers = sorted(membership["secid"].unique().tolist())
    print(f"Layer 2 [2/7]: loading adjusted prices for {len(tickers)} instruments...", flush=True)
    prices, calendar = load_adjusted_prices(
        args.db, tickers, end_date=membership["tradedate"].max()
    )
    print(f"Loaded {len(calendar)} sessions x {len(prices.columns)} instruments.", flush=True)
    adjacent_returns = build_adjacent_log_returns(prices)
    portfolio_returns, stale, terminal = mark_portfolio_returns(prices)

    # Keep the pre-membership warm-up history for the 240-session RS formation window.
    source_calendar = calendar
    print("Layer 2 [3/7]: constructing RS/RV signals...", flush=True)
    signals = build_rebalance_signals(membership, adjacent_returns, source_calendar)
    rebalance_dates = fixed_rebalance_dates(signals, source_calendar, REBALANCE_INTERVAL)
    print(f"Built {len(signals):,} selected-name observations across {signals['date'].nunique():,} signal dates.", flush=True)

    # Portfolio paths begin at PIT membership start; formation signals still use full warm-up history.
    simulation_start = membership["tradedate"].min()
    simulation_calendar = source_calendar[source_calendar >= simulation_start]
    portfolio_returns = portfolio_returns.loc[simulation_calendar]
    stale = stale.loc[simulation_calendar]
    terminal = terminal.loc[simulation_calendar]

    # The rebalance grid is anchored once at the first valid RS TOP10 date.
    print("Layer 2 [4/7]: simulating equal-weight A...", flush=True)
    a_daily, a_turnover = simulate_portfolio(
        portfolio_returns, stale, terminal, signals, rebalance_dates,
        mode="equal", seed=args.seed,
    )
    print("Layer 2 [5/7]: simulating RV-sized B...", flush=True)
    b_daily, b_turnover = simulate_portfolio(
        portfolio_returns, stale, terminal, signals, rebalance_dates,
        mode="rv", seed=args.seed,
    )
    print(f"Layer 2 [6/7]: running {args.random_permutations} randomized controls...", flush=True)
    random_metrics, random_daily = run_random_control(
        portfolio_returns, stale, terminal, signals, rebalance_dates,
        permutations=args.random_permutations, seed=args.seed,
    )
    random_daily.index = pd.to_datetime(b_daily["date"])

    print("Layer 2 [7/7]: calculating inference and writing reports...", flush=True)
    metrics = pd.DataFrame([
        {"variant": "A_equal_weight_RS", **calculate_metrics(a_daily), **a_turnover},
        {"variant": "B_RV60_sized_RS", **calculate_metrics(b_daily), **b_turnover},
    ])
    # Pandas quantile interpolates numeric values; boolean metrics such as
    # path_complete cannot be interpolated (NumPy boolean subtraction fails).
    # Summarize only numeric, non-boolean columns; preserve booleans as counts.
    random_summary_source = random_metrics.drop(columns=["permutation"])
    numeric_columns = random_summary_source.select_dtypes(include=["number"]).columns
    numeric_columns = [
        column for column in numeric_columns
        if not pd.api.types.is_bool_dtype(random_summary_source[column].dtype)
    ]
    random_metric_summary = random_summary_source[numeric_columns].agg([
        "mean", "median", lambda x: x.quantile(0.05), lambda x: x.quantile(0.95)
    ]).T
    random_metric_summary.columns = ["mean", "median", "p05", "p95"]
    boolean_summary = random_summary_source.select_dtypes(include=["bool"]).agg(["sum", "count"]).T
    if not boolean_summary.empty:
        boolean_summary.columns = ["true_count", "n"]
        boolean_summary["true_share"] = boolean_summary["true_count"] / boolean_summary["n"]
        boolean_summary.to_csv(args.report_dir / "random_control_boolean_summary.csv")
    random_metric_summary.to_csv(args.report_dir / "random_control_distribution.csv")
    random_metrics.to_csv(args.output_dir / "random_control_paths_summary.csv", index=False)

    inference = _paired_inference(a_daily, b_daily, args.bootstrap_reps, args.seed)
    c_mean_daily = np.nanmean(random_daily.to_numpy(float), axis=1)
    b_minus_c = b_daily["portfolio_return"].to_numpy(float) - c_mean_daily
    c_hac = hac_mean(b_minus_c, lag=59)
    inference.update({
        "mean_daily_return_difference_B_minus_mean_C": c_hac["mean"],
        "B_minus_mean_C_hac_p_value": c_hac["p_value"],
        "random_control_permutations": args.random_permutations,
    })

    b_metrics = calculate_metrics(b_daily)
    random_cagr = random_metrics["cagr"].dropna()
    random_vol = random_metrics["annualized_volatility"].dropna()
    random_mdd = random_metrics["max_drawdown"].dropna()
    random_sharpe = random_metrics["sharpe_zero_rf"].dropna()
    control_comparison = {
        "B_cagr_percentile_vs_C": float((random_cagr <= b_metrics.get("cagr", np.nan)).mean()) if len(random_cagr) else np.nan,
        "B_volatility_percentile_vs_C": float((random_vol <= b_metrics.get("annualized_volatility", np.nan)).mean()) if len(random_vol) else np.nan,
        "B_max_drawdown_percentile_vs_C": float((random_mdd <= b_metrics.get("max_drawdown", np.nan)).mean()) if len(random_mdd) else np.nan,
        "B_sharpe_percentile_vs_C": float((random_sharpe <= b_metrics.get("sharpe_zero_rf", np.nan)).mean()) if len(random_sharpe) else np.nan,
    }

    metrics.to_csv(args.report_dir / "portfolio_metrics.csv", index=False)
    pd.DataFrame([{"comparison": "A_minus_B", **inference}, control_comparison]).to_csv(
        args.report_dir / "paired_inference.csv", index=False,
    )
    signals.to_csv(args.output_dir / "rebalance_signals.csv", index=False)
    a_daily.to_csv(args.output_dir / "daily_A_equal_weight.csv", index=False)
    b_daily.to_csv(args.output_dir / "daily_B_rv_sized.csv", index=False)
    random_daily.to_csv(args.output_dir / "daily_C_random_mean_paths.csv", index_label="date")

    periods = []
    for label, start, end in [
        ("2005_2012", "2005-01-01", "2012-12-31"),
        ("2013_2019", "2013-01-01", "2019-12-31"),
        ("2020_2026", "2020-01-01", "2026-12-31"),
    ]:
        for variant, daily in [
            ("A_equal_weight_RS", a_daily),
            ("B_RV60_sized_RS", b_daily),
        ]:
            subset = daily.loc[pd.to_datetime(daily["date"]).between(start, end)]
            periods.append({"period": label, "variant": variant, **calculate_metrics(subset)})
    pd.DataFrame(periods).to_csv(args.report_dir / "period_summary.csv", index=False)

    metadata = {
        "experiment": "Layer 2 incremental RV60 sizing on frozen RS TOP10",
        "seed": args.seed,
        "random_assignment_permutations": args.random_permutations,
        "bootstrap_reps": args.bootstrap_reps,
        "formation_window": 240,
        "rv_window": 60,
        "rebalance_interval_source_sessions": REBALANCE_INTERVAL,
        "rebalance_anchor": str(rebalance_dates[0].date()),
        "rebalance_dates_count": len(rebalance_dates),
        "rv_weights": RV_WEIGHTS,
        "missing_rv_weight": 0.10,
        "quintile_method": "balanced rank quintiles over full signal-valid PIT TOP50 cohort; ties broken by SECID",
        "random_control": "date-wise permutation of the exact B weight multiset across the same RS TOP10 names",
        "return_policy": "adjacent adjusted-close log returns for signals; established RC-001 marked simple returns for portfolio path",
        "adjustment_scope": "corporate-action price-scale adjustments; cash dividends are not reinvested",
        "cash_return": 0.0,
        "transaction_costs": "excluded; gross results only",
        "terminal_policy": "zero recovery after 60 source sessions without a later valid quote; inferred proxy, not official delisting feed",
        "missing_rv_policy": "retain baseline 10% weight; flag and report",
        "decision_rule": "exploratory evidence review; no predeclared numeric return-risk pass threshold; trade-off to be judged from reported outcomes without claiming confirmatory status",
        "source_calendar": {
            "start": str(source_calendar.min().date()),
            "end": str(source_calendar.max().date()),
            "sessions": len(source_calendar),
            "simulation_start": str(simulation_calendar.min().date()),
            "simulation_sessions": len(simulation_calendar),
        },
        "signal_dates": int(signals["date"].nunique()),
        "missing_rv_selected_rows": int(signals["missing_rv"].sum()),
    }
    (args.output_dir / "run_metadata.json").write_text(
        json.dumps(metadata, indent=2, default=str), encoding="utf-8"
    )

    lines = [
        "# Layer 2 — RS TOP10 with RV60 sizing",
        "",
        "## Portfolio comparison",
        metrics.to_string(index=False),
        "",
        "## Paired inference and random-assignment control",
        pd.DataFrame([inference, control_comparison]).to_string(index=False),
        "",
        "## Interpretation boundary",
        "- A is equal-weight frozen RS TOP10; B applies RV60 quintile weights; C randomly permutes B's exact date-specific weight multiset across the same ten names.",
        "- The missing-RV rule retains the 10% baseline weight and is counted explicitly.",
        "- Return/risk trade-off is reviewed after seeing the results. This is exploratory decision-making, not a confirmatory pass/fail test.",
        "- Gross adjusted-price returns exclude cash-dividend reinvestment, costs, slippage, financing and capacity effects.",
        "- The 60-session zero-recovery terminal rule is an inferred proxy, not an official delisting feed.",
        "- No local database run is implied by publishing this code.",
    ]
    report_path = args.report_dir / "LAYER2_RV_SIZING_REPORT.md"
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Layer 2 experiment complete. Report: {report_path}")


if __name__ == "__main__":
    main()
