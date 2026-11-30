from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr


def _hac_mean(values: np.ndarray, max_lag: int) -> dict:
    x = np.asarray(values, dtype=float)
    valid = np.isfinite(x)
    n = int(valid.sum())
    if n < 30:
        return {"n_dates": n, "mean": float(np.nanmean(x)) if n else np.nan,
                "se": np.nan, "t_stat": np.nan, "p_value": np.nan}
    mean = float(np.nanmean(x))
    residual = x - mean
    long_run = float(np.mean(residual[valid] ** 2))
    lag_limit = min(int(max_lag), len(x) - 1)
    for lag in range(1, lag_limit + 1):
        pair = np.isfinite(residual[lag:]) & np.isfinite(residual[:-lag])
        if pair.any():
            covariance = float(np.mean(residual[lag:][pair] * residual[:-lag][pair]))
            long_run += 2 * (1 - lag / (lag_limit + 1)) * covariance
    se = float(np.sqrt(max(long_run, 0) / n))
    statistic = mean / se if se > 0 else np.nan
    return {
        "n_dates": n, "mean": mean, "se": se, "t_stat": statistic,
        "p_value": float(2 * norm.sf(abs(statistic))) if np.isfinite(statistic) else np.nan,
    }


def _bh(values: pd.Series) -> pd.Series:
    p = pd.to_numeric(values, errors="coerce")
    out = pd.Series(np.nan, index=p.index, dtype=float)
    valid = p.dropna().sort_values()
    if valid.empty:
        return out
    m = len(valid)
    adjusted = np.minimum.accumulate((valid.to_numpy() * m / np.arange(1, m + 1))[::-1])[::-1]
    out.loc[valid.index] = np.minimum(adjusted, 1.0)
    return out


def run(panel: pd.DataFrame, docs_dir, machine_dir) -> pd.DataFrame:
    rows = []
    strata = ("top_10", "11_25", "26_50")
    for (window, horizon), combo in panel.groupby(
        ["formation_window", "future_horizon"], sort=True
    ):
        dates = sorted(combo["tradedate"].unique())
        for band in strata:
            band_data = combo.loc[combo["pit_rank_band"] == band]
            daily = []
            for date in dates:
                sample = band_data.loc[band_data["tradedate"] == date]
                matched = sample.loc[sample["future_observed"]]
                if len(matched) < 6 or matched["signal"].nunique() < 3:
                    continue
                ic = spearmanr(
                    matched["signal"].to_numpy(),
                    matched["future_relative_return"].to_numpy(),
                ).statistic
                # Descriptive within-band signal slope, in relative-return units per
                # one full signal-percentile range. This is not a portfolio return.
                x = matched["signal_rank_pct"].to_numpy(dtype=float)
                y = matched["future_relative_return"].to_numpy(dtype=float)
                slope = (
                    float(np.cov(x, y, ddof=0)[0, 1] / np.var(x))
                    if np.var(x) > 0 else np.nan
                )
                daily.append({
                    "tradedate": pd.Timestamp(date),
                    "rank_ic": float(ic) if np.isfinite(ic) else np.nan,
                    "signal_slope": slope,
                    "n_signal": int(len(sample)),
                    "n_matched": int(len(matched)),
                    "coverage": float(len(matched) / len(sample)) if len(sample) else np.nan,
                })
            daily_frame = pd.DataFrame(daily)
            for metric in ("rank_ic", "signal_slope"):
                values = (
                    daily_frame[metric].to_numpy(dtype=float)
                    if not daily_frame.empty else np.array([], dtype=float)
                )
                stats = _hac_mean(values, max(int(window), int(horizon)) - 1)
                rows.append({
                    "formation_window": int(window),
                    "future_horizon": int(horizon),
                    "pit_rank_band": band,
                    "metric": metric,
                    **stats,
                    "mean_daily_coverage": (
                        float(daily_frame["coverage"].mean()) if not daily_frame.empty else np.nan
                    ),
                    "mean_signal_cohort": (
                        float(daily_frame["n_signal"].mean()) if not daily_frame.empty else np.nan
                    ),
                    "mean_matched_cohort": (
                        float(daily_frame["n_matched"].mean()) if not daily_frame.empty else np.nan
                    ),
                })
    summary = pd.DataFrame(rows)
    # One predeclared secondary family: 12 combinations x 3 PIT rank bands
    # x 2 metrics. Rank IC and slope are both reported; BH covers all 72 tests.
    summary["q_value"] = _bh(summary["p_value"])
    machine_dir.mkdir(parents=True, exist_ok=True)
    summary.to_csv(machine_dir / "f2_pit_selection_summary.csv", index=False)
    summary.to_csv(docs_dir / "F2_PIT_SELECTION_SUMMARY.csv", index=False)
    return summary
