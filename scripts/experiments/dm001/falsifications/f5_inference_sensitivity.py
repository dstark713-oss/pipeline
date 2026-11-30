from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import norm


def _hac(values: np.ndarray, bandwidth: int) -> dict:
    x = np.asarray(values, dtype=float)
    valid = np.isfinite(x)
    n = int(valid.sum())
    if n < 30:
        return {"n_dates": n, "mean": float(np.nanmean(x)) if n else np.nan,
                "se": np.nan, "t_stat": np.nan, "p_value": np.nan}
    mean = float(np.nanmean(x))
    residual = x - mean
    long_run = float(np.mean(residual[valid] ** 2))
    lag_limit = min(int(bandwidth), len(x) - 1)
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


def _bootstrap_ci(
    values: np.ndarray, block_length: int, reps: int, rng: np.random.Generator
) -> tuple[float, float]:
    x = np.asarray(values, dtype=float)
    total = len(x)
    if np.isfinite(x).sum() < 100 or total < 100 or reps < 100:
        return np.nan, np.nan
    block = min(max(1, int(block_length)), total)
    blocks_needed = int(np.ceil(total / block))
    offsets = np.arange(block)
    estimates = np.full(reps, np.nan)
    for start in range(0, reps, 100):
        count = min(100, reps - start)
        starts = rng.integers(0, total, size=(count, blocks_needed))
        indices = (starts[:, :, None] + offsets[None, None, :]) % total
        indices = indices.reshape(count, -1)[:, :total]
        sample = x[indices]
        finite = np.isfinite(sample)
        sums = np.where(finite, sample, 0).sum(axis=1)
        counts = finite.sum(axis=1)
        estimates[start:start + count] = np.divide(
            sums, counts, out=np.full(count, np.nan), where=counts > 0
        )
    estimates = estimates[np.isfinite(estimates)]
    if len(estimates) < reps * 0.9:
        return np.nan, np.nan
    return float(np.quantile(estimates, 0.025)), float(np.quantile(estimates, 0.975))


def run(daily_path, docs_dir, machine_dir, bootstrap_reps=2000):
    if not daily_path.exists():
        raise FileNotFoundError(
            f"Primary DM-001 daily_statistics.csv not found: {daily_path}. "
            "Run the primary experiment before F5."
        )
    daily = pd.read_csv(daily_path, parse_dates=["tradedate"])
    required = {
        "tradedate", "formation_window", "future_horizon",
        "rank_ic", "quintile_q5_q1_spread",
    }
    if required - set(daily.columns):
        raise ValueError(f"Primary daily statistics missing columns: {sorted(required - set(daily.columns))}")

    rows = []
    rng = np.random.default_rng(20261201)
    for (window, horizon), sample in daily.groupby(
        ["formation_window", "future_horizon"], sort=True
    ):
        sample = sample.sort_values("tradedate")
        expected = pd.date_range(sample["tradedate"].min(), sample["tradedate"].max(), freq="B")
        # Do not compress observed dates: retain the source rows and their NaNs.
        # The primary file already contains every source-calendar date per combination.
        for metric in ("rank_ic", "quintile_q5_q1_spread"):
            values = sample[metric].to_numpy(dtype=float)
            base = max(int(window), int(horizon)) - 1
            for multiplier in (1.0, 1.5, 2.0):
                bandwidth = int(np.ceil(base * multiplier))
                stats = _hac(values, bandwidth)
                rows.append({
                    "formation_window": int(window),
                    "future_horizon": int(horizon),
                    "metric": metric,
                    "method": "HAC",
                    "multiplier": multiplier,
                    "bandwidth_or_block_length": bandwidth,
                    "bootstrap_reps": 0,
                    **stats,
                    "ci_95_low": np.nan,
                    "ci_95_high": np.nan,
                })
            for multiplier in (1.0, 1.5, 2.0):
                block = int(np.ceil((base + 1) * multiplier))
                low, high = _bootstrap_ci(values, block, bootstrap_reps, rng)
                rows.append({
                    "formation_window": int(window),
                    "future_horizon": int(horizon),
                    "metric": metric,
                    "method": "circular_moving_block_bootstrap",
                    "multiplier": multiplier,
                    "bandwidth_or_block_length": block,
                    "bootstrap_reps": int(bootstrap_reps),
                    "n_dates": int(np.isfinite(values).sum()),
                    "mean": float(np.nanmean(values)) if np.isfinite(values).any() else np.nan,
                    "se": np.nan, "t_stat": np.nan, "p_value": np.nan,
                    "ci_95_low": low, "ci_95_high": high,
                })

    result = pd.DataFrame(rows)
    hac = result.loc[result["method"] == "HAC"].copy()
    hac["q_value"] = np.nan
    for multiplier, idx in hac.groupby("multiplier").groups.items():
        hac.loc[idx, "q_value"] = _bh(hac.loc[idx, "p_value"]).to_numpy()
    result = result.merge(
        hac[["formation_window", "future_horizon", "metric", "multiplier", "q_value"]],
        on=["formation_window", "future_horizon", "metric", "multiplier"],
        how="left",
    )
    machine_dir.mkdir(parents=True, exist_ok=True)
    result.to_csv(machine_dir / "f5_inference_sensitivity.csv", index=False)
    result.to_csv(docs_dir / "F5_INFERENCE_SENSITIVITY.csv", index=False)
    return result
