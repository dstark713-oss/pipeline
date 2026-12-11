from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, brier_score_loss,
    confusion_matrix, log_loss, matthews_corrcoef,
    precision_score, recall_score,
)


def _sample_weights(frame: pd.DataFrame, mode: str) -> np.ndarray:
    if mode in {"natural", "natural_rows"}:
        return np.ones(len(frame), dtype=float)
    if mode != "equal_asset":
        raise ValueError(f"Unknown instrument weighting mode: {mode}")
    counts = frame.groupby("instrument_id")["instrument_id"].transform("count").to_numpy(float)
    weights = 1.0 / counts
    return weights / weights.mean()


def _purged_training(
    frame: pd.DataFrame, validation_start: pd.Timestamp, rolling_years: int | None = None
) -> pd.DataFrame:
    end_col = "target_end_close_date"
    mask = (frame["decision_date"] < validation_start) & (frame[end_col] < validation_start)
    if rolling_years is not None:
        mask &= frame["decision_date"] >= validation_start - pd.DateOffset(years=rolling_years)
    return frame.loc[mask].copy()


def _score_probability(y: np.ndarray, p: np.ndarray, weights: np.ndarray) -> float:
    return float(np.average((p - y) ** 2, weights=weights))


def _metrics(frame: pd.DataFrame) -> dict:
    y = frame["actual_class"].to_numpy(int)
    p = np.clip(frame["prob_increase"].to_numpy(float), 1e-8, 1 - 1e-8)
    pred = (p >= 0.5).astype(int)
    cm = confusion_matrix(y, pred, labels=[0, 1])
    bins = np.linspace(0.0, 1.0, 11)
    calibration_error = 0.0
    for left, right in zip(bins[:-1], bins[1:]):
        mask = (p >= left) & (p < right if right < 1.0 else p <= right)
        if mask.any():
            calibration_error += float(mask.mean()) * abs(float(y[mask].mean()) - float(p[mask].mean()))
    p_rank = pd.Series(p).rank(method="average").to_numpy(float)
    y_rank = pd.Series(y).rank(method="average").to_numpy(float)
    association_rho = float(np.corrcoef(p_rank, y_rank)[0, 1]) if np.std(p_rank) and np.std(y_rank) else np.nan
    return {
        "n": int(len(frame)),
        "positive_rate": float(np.mean(y)),
        "mean_probability": float(np.mean(p)),
        "calibration_error_10bin": float(calibration_error),
        "association_spearman_rho": association_rho,
        "brier": float(brier_score_loss(y, p)),
        "log_loss": float(log_loss(y, p, labels=[0, 1])),
        "accuracy": float(accuracy_score(y, pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y, pred)) if len(np.unique(y)) == 2 else np.nan,
        "mcc": float(matthews_corrcoef(y, pred)) if len(np.unique(y)) == 2 else np.nan,
        "precision": float(precision_score(y, pred, zero_division=0)),
        "recall": float(recall_score(y, pred, zero_division=0)),
        "tn": int(cm[0, 0]), "fp": int(cm[0, 1]),
        "fn": int(cm[1, 0]), "tp": int(cm[1, 1]),
    }


def _block_bootstrap_intervals(
    frame: pd.DataFrame, repetitions: int = 300,
    block_days: int = 40, seed: int = 17,
) -> dict[str, tuple[float, float]]:
    metric_names = ("brier", "log_loss", "balanced_accuracy", "mcc")
    ordered = frame.sort_values("decision_date").reset_index(drop=True)
    date_codes, unique_dates = pd.factorize(ordered["decision_date"], sort=True)
    n_dates = len(unique_dates)
    if n_dates < max(30, block_days * 2):
        return {name: (np.nan, np.nan) for name in metric_names}
    groups = [np.flatnonzero(date_codes == i) for i in range(n_dates)]
    y_all = ordered["actual_class"].to_numpy(int)
    p_all = np.clip(ordered["prob_increase"].to_numpy(float), 1e-8, 1 - 1e-8)
    rng = np.random.default_rng(seed)
    values = {name: [] for name in metric_names}
    blocks_needed = int(np.ceil(n_dates / block_days))
    offsets = np.arange(block_days)
    for _ in range(repetitions):
        date_indices = np.concatenate([
            (int(rng.integers(0, n_dates)) + offsets) % n_dates
            for _ in range(blocks_needed)
        ])[:n_dates]
        row_indices = np.concatenate([groups[i] for i in date_indices])
        y = y_all[row_indices]
        p = p_all[row_indices]
        pred = p >= 0.5
        brier = float(np.mean((p - y) ** 2))
        logloss = float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
        positives = y == 1
        negatives = ~positives
        tpr = float(np.mean(pred[positives])) if positives.any() else np.nan
        tnr = float(np.mean(~pred[negatives])) if negatives.any() else np.nan
        balanced = float((tpr + tnr) / 2.0) if positives.any() and negatives.any() else np.nan
        tp = int(np.sum(pred & positives)); fp = int(np.sum(pred & negatives))
        fn = int(np.sum((~pred) & positives)); tn = int(np.sum((~pred) & negatives))
        denom = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
        mcc = float((tp * tn - fp * fn) / denom) if denom and positives.any() and negatives.any() else np.nan
        for name, value in zip(metric_names, (brier, logloss, balanced, mcc)):
            if np.isfinite(value):
                values[name].append(value)
    return {
        name: tuple(np.quantile(sample, [0.025, 0.975]).astype(float)) if sample else (np.nan, np.nan)
        for name, sample in values.items()
    }


def _permutation_pvalue(
    frame: pd.DataFrame, permutations: int = 9999, min_shift: int = 40, seed: int = 17
) -> float:
    """Circular-shift Spearman test using FFT-computed correlations.

    All circular-shift statistics are computed once in O(n log n), then the
    requested Monte Carlo shifts are sampled from the admissible range. This
    avoids the former Python loop that recomputed np.roll/corrcoef per draw.
    """
    ordered = frame.sort_values("decision_date")
    p = ordered["prob_increase"].to_numpy(float)
    y = ordered["actual_class"].to_numpy(int)
    n = len(y)
    if n < 2 * min_shift + 20 or np.std(p) == 0 or np.std(y) == 0:
        return np.nan

    p_rank = pd.Series(p).rank(method="average").to_numpy(float)
    y_rank = pd.Series(y).rank(method="average").to_numpy(float)
    x_centered = p_rank - p_rank.mean()
    y_centered = y_rank - y_rank.mean()
    denominator = float(np.linalg.norm(x_centered) * np.linalg.norm(y_centered))
    if denominator == 0:
        return np.nan

    # corr[s] equals corr(roll(p_rank, s), y_rank), up to FFT round-off.
    cross_products = np.fft.ifft(
        np.conjugate(np.fft.fft(x_centered)) * np.fft.fft(y_centered)
    ).real
    shift_correlations = cross_products / denominator
    observed = float(np.dot(x_centered, y_centered) / denominator)

    rng = np.random.default_rng(seed)
    shifts = rng.integers(min_shift, n - min_shift, size=permutations)
    sampled_statistics = shift_correlations[shifts]
    exceed = int(np.count_nonzero(sampled_statistics >= observed - 1e-12))
    return (exceed + 1) / (permutations + 1)


def _holm(p_values: Iterable[float], family_size: int = 20) -> list[float]:
    values = np.asarray(list(p_values), dtype=float)
    out = np.full(len(values), np.nan)
    valid = np.flatnonzero(np.isfinite(values))
    if not len(valid):
        return out.tolist()
    order = valid[np.argsort(values[valid])]
    m = max(int(family_size), len(order))
    adjusted = np.maximum.accumulate([(m - i) * values[idx] for i, idx in enumerate(order)])
    for idx, value in zip(order, adjusted):
        out[idx] = min(1.0, float(value))
    return out.tolist()
