from __future__ import annotations

import numpy as np


def contiguous_runs(positions: np.ndarray) -> list[np.ndarray]:
    """Return positional index arrays for maximal consecutive canonical runs."""
    p = np.asarray(positions, dtype=np.int64)
    if p.ndim != 1 or (len(p) and np.any(np.diff(p) <= 0)):
        raise ValueError("Canonical positions must be a strictly increasing 1D array")
    if not len(p):
        return []
    cuts = np.flatnonzero(np.diff(p) != 1) + 1
    return [part for part in np.split(np.arange(len(p)), cuts) if len(part)]


def sequence_lengths(positions: np.ndarray) -> list[int]:
    return [int(len(run)) for run in contiguous_runs(positions)]


def filter_with_gaps(model, observations: np.ndarray, positions: np.ndarray,
                     *, initial_posterior: np.ndarray | None = None,
                     previous_position: int | None = None,
                     initial_distribution: np.ndarray | None = None):
    """Causal filtering; gaps reset to train initial distribution, never bridge."""
    x = np.asarray(observations, dtype=float)
    p = np.asarray(positions, dtype=np.int64)
    if x.ndim != 2 or p.shape != (len(x),) or not np.isfinite(x).all():
        raise ValueError("Filtering requires finite 2D observations and matching positions")
    if len(p) and np.any(np.diff(p) <= 0):
        raise ValueError("Filtering positions must be strictly increasing")
    out = np.full((len(x), model.n_states), np.nan, dtype=float)
    resets = np.zeros(len(x), dtype=bool)
    reasons = np.full(len(x), "CONTINUATION", dtype=object)
    prior = np.asarray(initial_distribution if initial_distribution is not None else model.startprob_, dtype=float)
    previous = None if initial_posterior is None else np.asarray(initial_posterior, dtype=float)
    prev_pos = previous_position
    for i, row in enumerate(x):
        adjacent = previous is not None and prev_pos is not None and int(p[i]) == int(prev_pos) + 1
        if not adjacent:
            previous = prior.copy()
            resets[i] = True
            reasons[i] = "INITIAL" if i == 0 and initial_posterior is None else "GAP_RESET"
        out[i] = model.filter_one(row, previous, transition=adjacent)
        previous = out[i]
        prev_pos = int(p[i])
    return out, resets, reasons, previous, prev_pos
