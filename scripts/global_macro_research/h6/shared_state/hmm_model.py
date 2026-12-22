from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.special import logsumexp
from sklearn.cluster import KMeans

HMM_SEEDS = (29, 30, 31, 32, 33)
HMM_MAX_ITER = 200
HMM_TOL = 1e-4
HMM_COVARIANCE_FLOOR = 1e-6


@dataclass
class DiagonalGaussianHMM:
    startprob_: np.ndarray
    transmat_: np.ndarray
    means_: np.ndarray
    covars_: np.ndarray
    converged_: bool
    n_iter_: int
    log_likelihood_: float
    n_states: int

    def _log_emission(self, x):
        diff = x[:, None, :] - self.means_[None, :, :]
        return -0.5 * (
            self.means_.shape[1] * np.log(2.0 * np.pi)
            + np.log(self.covars_).sum(axis=1)[None, :]
            + (diff * diff / self.covars_[None, :, :]).sum(axis=2)
        )

    def filter_one(self, observation, previous):
        log_prior = np.log(np.maximum(np.asarray(previous) @ self.transmat_, 1e-300))
        log_post = log_prior + self._log_emission(np.asarray(observation, dtype=float)[None, :])[0]
        log_post -= logsumexp(log_post)
        return np.exp(log_post)

    def filter_sequences(self, x, lengths):
        x = np.asarray(x, dtype=float)
        result = np.empty((len(x), self.n_states), dtype=float)
        offset = 0
        for length in lengths:
            prior = self.startprob_.copy()
            for i in range(offset, offset + int(length)):
                result[i] = self.filter_one(x[i], prior)
                prior = result[i]
            offset += int(length)
        if offset != len(x):
            raise ValueError("Sequence lengths do not sum to observations")
        return result


def _forward_backward(model, x, lengths):
    log_b = model._log_emission(x)
    gamma = np.zeros((len(x), model.n_states), dtype=float)
    xi_sum = np.zeros((model.n_states, model.n_states), dtype=float)
    total_ll = 0.0
    offset = 0
    for length in lengths:
        n = int(length)
        seq = log_b[offset:offset+n]
        alpha = np.empty((n, model.n_states))
        alpha[0] = np.log(np.maximum(model.startprob_, 1e-300)) + seq[0]
        for t in range(1, n):
            alpha[t] = seq[t] + logsumexp(alpha[t-1][:, None] + np.log(np.maximum(model.transmat_, 1e-300)), axis=0)
        ll = float(logsumexp(alpha[-1]))
        beta = np.zeros((n, model.n_states))
        for t in range(n-2, -1, -1):
            beta[t] = logsumexp(
                np.log(np.maximum(model.transmat_, 1e-300))
                + seq[t+1][None, :] + beta[t+1][None, :], axis=1
            )
        log_gamma = alpha + beta - ll
        g = np.exp(log_gamma - logsumexp(log_gamma, axis=1)[:, None])
        gamma[offset:offset+n] = g
        for t in range(n-1):
            log_xi = (alpha[t][:, None] + np.log(np.maximum(model.transmat_, 1e-300))
                      + seq[t+1][None, :] + beta[t+1][None, :] - ll)
            xi_sum += np.exp(log_xi - logsumexp(log_xi))
        total_ll += ll
        offset += n
    return gamma, xi_sum, total_ll


def _initialize(x, lengths, k, seed):
    km = KMeans(n_clusters=k, n_init=1, random_state=seed, algorithm="lloyd")
    labels = km.fit_predict(x)
    global_var = np.maximum(np.var(x, axis=0), HMM_COVARIANCE_FLOOR)
    means = km.cluster_centers_.astype(float)
    covars = np.vstack([
        np.maximum(np.var(x[labels == state], axis=0), HMM_COVARIANCE_FLOOR)
        if np.any(labels == state) else global_var
        for state in range(k)
    ])
    counts = np.full((k, k), 0.5, dtype=float)
    start_counts = np.full(k, 0.5, dtype=float)
    offset = 0
    for length in lengths:
        seq_labels = labels[offset:offset+length]
        if len(seq_labels):
            start_counts[seq_labels[0]] += 1
        for a, b in zip(seq_labels[:-1], seq_labels[1:]):
            counts[a, b] += 1
        offset += length
    trans = counts / counts.sum(axis=1, keepdims=True)
    start = start_counts / start_counts.sum()
    return DiagonalGaussianHMM(start, trans, means, covars, False, 0, -np.inf, k)


def fit_diagonal_hmm(observations: np.ndarray, lengths: list[int], k: int):
    x = np.asarray(observations, dtype=float)
    lengths = [int(v) for v in lengths if int(v) > 0]
    if x.ndim != 2 or not np.isfinite(x).all() or sum(lengths) != len(x):
        raise ValueError("HMM training data/sequence lengths are invalid")
    if k not in (2, 3) or len(x) <= k * x.shape[1]:
        raise ValueError("Insufficient observations for registered HMM fit")
    candidates = []
    for seed in HMM_SEEDS:
        try:
            model = _initialize(x, lengths, k, seed)
            previous_ll = -np.inf
            for iteration in range(1, HMM_MAX_ITER + 1):
                gamma, xi, ll = _forward_backward(model, x, lengths)
                start_sum = np.zeros(k)
                offset = 0
                trans_counts = np.full((k, k), 1e-8)
                for length in lengths:
                    start_sum += gamma[offset]
                    if length > 1:
                        # Recompute per-sequence xi contributions through local forward/backward.
                        _, local_xi, _ = _forward_backward(model, x[offset:offset+length], [length])
                        trans_counts += local_xi
                    offset += length
                weights = gamma.sum(axis=0)
                means = (gamma.T @ x) / np.maximum(weights[:, None], 1e-12)
                diff = x[:, None, :] - means[None, :, :]
                covars = (gamma[:, :, None] * diff * diff).sum(axis=0) / np.maximum(weights[:, None], 1e-12)
                model.startprob_ = start_sum / start_sum.sum()
                model.transmat_ = trans_counts / trans_counts.sum(axis=1, keepdims=True)
                model.means_ = means
                model.covars_ = np.maximum(covars, HMM_COVARIANCE_FLOOR)
                if np.isfinite(previous_ll) and abs(ll - previous_ll) <= HMM_TOL * (1.0 + abs(previous_ll)):
                    model.converged_ = True
                    model.n_iter_ = iteration
                    model.log_likelihood_ = ll
                    break
                previous_ll = ll
            if model.converged_ and np.isfinite(model.means_).all() and np.isfinite(model.covars_).all():
                candidates.append(model)
        except (ValueError, FloatingPointError, np.linalg.LinAlgError):
            continue
    if not candidates:
        return None
    return max(candidates, key=lambda item: item.log_likelihood_)
