"""Summary tables and human-readable reporting for DM-002 Part 1."""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

from .config import FUTURE_HORIZONS, PERIODS
from .statistics import benjamini_hochberg, hac_mean


def build_summaries(daily: pd.DataFrame, regressions: pd.DataFrame):
    rows = []
    metric_specs = [
        ("conditional_activity_beta", regressions, "activity_surprise", "n_regression"),
        ("rank_ic", daily, "rank_ic", "n_future"),
        ("q5_q1", daily, "q5_q1", "n_signal"),
    ]
    for metric, frame, column, count_column in metric_specs:
        for horizon in FUTURE_HORIZONS:
            subset = frame.loc[frame["future_horizon"].eq(horizon)]
            values = subset[column].to_numpy(dtype=float)
            inference = hac_mean(values, max_lag=horizon - 1)
            rows.append({
                "metric": metric, "horizon": horizon,
                "mean": float(np.nanmean(values)) if np.isfinite(values).any() else np.nan,
                "median": float(np.nanmedian(values)) if np.isfinite(values).any() else np.nan,
                "valid_dates": int(np.isfinite(values).sum()),
                "mean_cross_section_n": float(subset.loc[subset[count_column].gt(0), count_column].mean()) if subset[count_column].gt(0).any() else np.nan,
                "mean_outcome_coverage": float(daily.loc[daily["future_horizon"].eq(horizon), "coverage"].mean()),
                **{f"mean_future_{q.lower()}": float(daily.loc[daily["future_horizon"].eq(horizon), f"mean_future_{q.lower()}"].mean()) if f"mean_future_{q.lower()}" in daily and daily.loc[daily["future_horizon"].eq(horizon), f"mean_future_{q.lower()}"].notna().any() else np.nan for q in ("Q1", "Q2", "Q3", "Q4", "Q5")},
                "hac_se": inference["se"], "hac_t": inference["t_stat"],
                "p_value": inference["p_value"],
            })
    summary = pd.DataFrame(rows)
    summary["bh_q"] = np.nan
    for _, indices in summary.groupby("metric").groups.items():
        summary.loc[indices, "bh_q"] = benjamini_hochberg(summary.loc[indices, "p_value"])

    period_rows = []
    for metric, frame, column, count_column in metric_specs:
        for horizon in FUTURE_HORIZONS:
            subset = frame.loc[frame["future_horizon"].eq(horizon)]
            for label, start, end in PERIODS:
                mask = pd.to_datetime(subset["tradedate"]).between(start, end)
                values = subset.loc[mask, column].to_numpy(dtype=float)
                period_rows.append({
                    "metric": metric, "horizon": horizon, "period": label,
                    "mean": float(np.nanmean(values)) if np.isfinite(values).any() else np.nan,
                    "valid_dates": int(np.isfinite(values).sum()),
                })
    return summary, pd.DataFrame(period_rows)


def write_report(path: Path, summary: pd.DataFrame, periods: pd.DataFrame, metadata: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# DM-002 Part 1 — Daily VALUE surprise and future relative returns",
        "",
        "Primary statistical experiment. No predictive model, portfolio simulation, or trading rule is included.",
        "", "## Source and execution", "",
        f"- Source database: {metadata['database_path']}",
        f"- PIT membership: {metadata['membership_path']}",
        f"- Calendar: {metadata['calendar_start']} through {metadata['calendar_end']}",
        f"- PIT securities: {metadata['pit_tickers']}",
        f"- Calendar sessions: {metadata['calendar_sessions']}",
        "", "## Signal definition", "",
        "Daily VALUE is summed across TQBR/EQBR. The signal is log(VALUE) relative to the preceding 60-session median and 1.4826 × MAD. At least 40 valid positive historical observations are required. The current date is excluded. Zero/non-finite MAD produces a missing signal.",
        "", "## Main results", "", summary.to_markdown(index=False),
        "", "## Period diagnostics", "", periods.to_markdown(index=False),
        "", "## Interpretation boundary", "",
        "The primary result is the mean daily conditional activity coefficient from cross-sectional OLS, with predictors standardized within each date and controls for past relative returns (20/60/120/240), RV60, and log trailing mean VALUE60. HAC lags are horizon minus one; BH correction is applied separately to the three-horizon family for each reported metric.",
        "",
        "The activity cohort is defined by signal availability. Univariate statistics use this cohort; the conditional regression uses its complete-case subset for all predeclared controls. Future relative returns are centered on the median among matched outcomes in the activity cohort.",
        "",
        "These are in-sample historical associations in a PIT TOP50 universe. Statistical significance does not establish out-of-sample predictive validity, causality, alpha, or net economic value.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
