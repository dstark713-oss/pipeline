from __future__ import annotations

import numpy as np
from scipy.stats import norm

from .config import TRADING_DAYS_PER_YEAR


def hac_mean(values: np.ndarray, lag: int = 59) -> dict:
    series = np.asarray(values, dtype=float)
    valid = np.isfinite(series)
    n = int(valid.sum())
    if n < 30:
        return {"n": n, "mean": float(np.nanmean(series)) if n else np.nan, "se": np.nan, "p_value": np.nan}
    mean = float(np.nanmean(series))
    centered = series - mean
    long_run_variance = float(np.sum(centered[valid] ** 2) / n)
    max_lag = min(lag, len(series) - 1)
    for offset in range(1, max_lag + 1):
        pair = np.isfinite(centered[offset:]) & np.isfinite(centered[:-offset])
        if pair.any():
            covariance = float(np.sum(centered[offset:][pair] * centered[:-offset][pair]) / n)
            long_run_variance += 2.0 * (1.0 - offset / (max_lag + 1)) * covariance
    standard_error = float(np.sqrt(max(long_run_variance, 0.0) / n))
    if not np.isfinite(standard_error) or standard_error <= 0:
        return {"n": n, "mean": mean, "se": standard_error, "p_value": np.nan}
    statistic = mean / standard_error
    return {"n": n, "mean": mean, "se": standard_error, "t_stat": statistic, "p_value": float(2.0 * norm.sf(abs(statistic)))}


def circular_block_bootstrap(values: np.ndarray, reps: int, block_length: int, seed: int) -> tuple[float, float]:
    series = np.asarray(values, dtype=float)
    n = len(series)
    if n < 100 or np.isfinite(series).sum() < 100:
        return np.nan, np.nan
    block_length = min(block_length, n)
    blocks_needed = int(np.ceil(n / block_length))
    offsets = np.arange(block_length)
    rng = np.random.default_rng(seed)
    estimates = np.empty(reps, dtype=float)
    batch_size = 128
    for start in range(0, reps, batch_size):
        batch = min(batch_size, reps - start)
        starts = rng.integers(0, n, size=(batch, blocks_needed))
        indices = ((starts[:, :, None] + offsets[None, None, :]) % n).reshape(batch, -1)[:, :n]
        sample = series[indices]
        mask = np.isfinite(sample)
        counts = mask.sum(axis=1)
        estimates[start:start + batch] = np.divide(
            np.where(mask, sample, 0.0).sum(axis=1), counts,
            out=np.full(batch, np.nan), where=counts > 0,
        )
    estimates = estimates[np.isfinite(estimates)]
    if len(estimates) < max(50, reps // 2):
        return np.nan, np.nan
    return float(np.quantile(estimates, 0.025)), float(np.quantile(estimates, 0.975))


def paired_risk_bootstrap(
    baseline: np.ndarray, candidate: np.ndarray, reps: int, block_length: int, seed: int
) -> tuple[float, float]:
    a = np.asarray(baseline, dtype=float)
    b = np.asarray(candidate, dtype=float)
    valid = np.isfinite(a) & np.isfinite(b)
    if int(valid.sum()) < 100:
        return np.nan, np.nan
    # Keep original calendar positions; missing paired dates are not compressed away.
    n = len(a)
    block_length = min(block_length, n)
    blocks_needed = int(np.ceil(n / block_length))
    offsets = np.arange(block_length)
    rng = np.random.default_rng(seed)
    differences = np.empty(reps, dtype=float)
    batch_size = 128
    for start in range(0, reps, batch_size):
        batch = min(batch_size, reps - start)
        starts = rng.integers(0, n, size=(batch, blocks_needed))
        indices = ((starts[:, :, None] + offsets[None, None, :]) % n).reshape(batch, -1)[:, :n]
        sample_a, sample_b = a[indices], b[indices]
        differences[start:start + batch] = (
            (np.nanstd(sample_b, axis=1, ddof=1) - np.nanstd(sample_a, axis=1, ddof=1))
            * np.sqrt(TRADING_DAYS_PER_YEAR)
        )
    return float(np.nanquantile(differences, 0.025)), float(np.nanquantile(differences, 0.975))
