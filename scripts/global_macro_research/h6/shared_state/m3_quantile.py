from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize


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
    max_iter: int = 2000,
    tolerance: float = 1e-10,
) -> RidgeQuantileFit:
    """L2-regularized linear quantile regression.

    Minimize sum(pinball_tau(y - X beta)) + alpha/2 * ||beta[1:]||_2^2.
    The intercept is not penalized. L-BFGS-B receives the exact piecewise
    subgradient, with the midpoint subgradient used at zero residuals.
    """
    values = np.asarray(x, dtype=float)
    target = np.asarray(y, dtype=float)
    if values.ndim != 2 or target.ndim != 1 or len(values) != len(target):
        raise ValueError("Ridge quantile inputs must be a 2D matrix and matching 1D target")
    if not len(target) or not np.isfinite(values).all() or not np.isfinite(target).all():
        raise ValueError("Ridge quantile inputs must be nonempty and finite")
    if not 0.0 < quantile < 1.0 or alpha < 0.0:
        raise ValueError("Invalid quantile or alpha")
    if max_iter < 1:
        raise ValueError("max_iter must be positive")

    design = np.column_stack([np.ones(len(values)), values])
    penalty = np.ones(design.shape[1], dtype=float)
    penalty[0] = 0.0
    initial = np.linalg.lstsq(design, target, rcond=None)[0]

    def objective_and_gradient(beta):
        errors = target - design @ beta
        loss = np.maximum(quantile * errors, (quantile - 1.0) * errors).sum()
        objective = float(loss + 0.5 * alpha * np.dot(beta[1:], beta[1:]))
        # d pinball_tau(y - Xb) / d(Xb): -tau above zero, 1-tau below.
        slope = (
            (1.0 - quantile)
            - (errors > 0.0).astype(float)
            - 0.5 * (errors == 0.0).astype(float)
        )
        gradient = design.T @ slope + alpha * penalty * beta
        return objective, gradient

    result = minimize(
        objective_and_gradient,
        initial,
        method="L-BFGS-B",
        jac=True,
        options={
            "maxiter": int(max_iter),
            "ftol": float(tolerance),
            "gtol": 1e-7,
            "maxls": 50,
        },
    )
    beta = np.asarray(result.x, dtype=float)
    objective, _ = objective_and_gradient(beta)
    converged = bool(result.success and np.isfinite(beta).all() and np.isfinite(objective))
    return RidgeQuantileFit(
        intercept=float(beta[0]),
        coef=beta[1:].copy(),
        quantile=float(quantile),
        alpha=float(alpha),
        n_iter=int(result.nit),
        converged=converged,
        objective=float(objective),
    )
