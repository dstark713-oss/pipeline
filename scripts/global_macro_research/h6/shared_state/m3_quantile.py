from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class RidgeQuantileFit:
    intercept: float
    coef: np.ndarray
    quantile: float
    alpha: float
    n_iter: int
    converged: bool
    objective: float

    def predict(self, x):
        values = np.asarray(x, dtype=float)
        return self.intercept + values @ self.coef


def fit_ridge_quantile(
    x,
    y,
    *,
    quantile: float,
    alpha: float = 1.0,
    rho: float = 0.1,
    max_iter: int = 2000,
    absolute_tolerance: float = 1e-6,
    relative_tolerance: float = 1e-5,
) -> RidgeQuantileFit:
    """L2-regularized linear quantile regression solved by deterministic ADMM.

    Objective: mean(pinball_tau(y - X beta)) + alpha/2 * ||beta[1:]||_2^2.
    The intercept is deliberately not penalized.
    """
    values = np.asarray(x, dtype=float)
    target = np.asarray(y, dtype=float)
    if values.ndim != 2 or target.ndim != 1 or len(values) != len(target):
        raise ValueError("Ridge quantile inputs must be a 2D matrix and matching 1D target")
    if not len(target) or not np.isfinite(values).all() or not np.isfinite(target).all():
        raise ValueError("Ridge quantile inputs must be nonempty and finite")
    if not 0.0 < quantile < 1.0 or alpha < 0.0 or rho <= 0.0:
        raise ValueError("Invalid quantile, alpha, or ADMM rho")
    if max_iter < 1:
        raise ValueError("max_iter must be positive")

    design = np.column_stack([np.ones(len(values)), values])
    n, p = design.shape
    penalty = np.eye(p)
    penalty[0, 0] = 0.0
    lhs = design.T @ design + (alpha / rho) * penalty
    beta = np.linalg.solve(lhs, design.T @ target)
    residual = target - design @ beta
    dual = np.zeros(n, dtype=float)
    converged = False
    objective = np.nan

    for iteration in range(1, max_iter + 1):
        beta = np.linalg.solve(
            lhs, design.T @ (target - residual - dual)
        )
        fitted = design @ beta
        previous_residual = residual.copy()
        value = target - fitted - dual
        threshold_low = (1.0 - quantile) / (n * rho)
        threshold_high = quantile / (n * rho)
        residual = np.where(
            value > threshold_high,
            value - threshold_high,
            np.where(value < -threshold_low, value + threshold_low, 0.0),
        )
        primal = fitted + residual - target
        dual = dual + primal
        primal_norm = float(np.linalg.norm(primal))
        dual_norm = float(rho * np.linalg.norm(design.T @ (residual - previous_residual)))
        eps_primal = np.sqrt(n) * absolute_tolerance + relative_tolerance * max(
            float(np.linalg.norm(fitted)), float(np.linalg.norm(residual)),
            float(np.linalg.norm(target)),
        )
        eps_dual = np.sqrt(p) * absolute_tolerance + relative_tolerance * float(
            np.linalg.norm(rho * design.T @ dual)
        )
        if primal_norm <= eps_primal and dual_norm <= eps_dual:
            converged = True
            break

    prediction = design @ beta
    errors = target - prediction
    pinball = np.maximum(quantile * errors, (quantile - 1.0) * errors).mean()
    objective = float(pinball + 0.5 * alpha * np.dot(beta[1:], beta[1:]))
    return RidgeQuantileFit(
        intercept=float(beta[0]),
        coef=np.asarray(beta[1:], dtype=float),
        quantile=float(quantile),
        alpha=float(alpha),
        n_iter=int(iteration),
        converged=bool(converged),
        objective=objective,
    )
