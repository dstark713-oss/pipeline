from __future__ import annotations

import hashlib
from functools import lru_cache
from typing import Iterable

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.interpolate import CubicSpline
from scipy.special import gammaln, ndtr, ndtri, stdtrit
from scipy.signal import lfilter

from scripts.global_macro_research.stage3_c4_baselines import (
    DEFAULT_BATCHES,
    DEFAULT_PATHS,
    DEFAULT_SEED,
    TAIL_ALPHA,
    _garch_path_sums,
    _sobol_uniform_batches,
)
from scripts.global_macro_research.stage3_c4_common import HORIZONS
from scripts.global_macro_research.volatility.data import ASSET_IDS, InstrumentSeries
from scripts.global_macro_research.volatility.h3b import (
    _finite_segments,
    _garch_filter,
    _history_for_forecast,
)

NU_MIN = 2.05
NU_MAX = 200.0
MIN_TRAIN_RETURNS = 100

# Approximate only the central interval; exact stdtrit handles both tails.
STUDENT_T_PPF_U_MIN = 1e-3
STUDENT_T_PPF_GRID_SIZE = 4_097
STUDENT_T_PPF_MAX_ABS_ERROR = 1e-9
STUDENT_T_PPF_VALIDATION_POINTS = 4_097
STUDENT_T_PPF_BACKEND = "CUBIC_SPLINE_NORMAL_SCORE_WITH_EXACT_TAILS"

@lru_cache(maxsize=8)
def _student_t_ppf_table(nu: float):
    """Build and validate a fold-specific t-quantile spline in normal-score space."""
    nu = float(nu)
    if not np.isfinite(nu) or not NU_MIN <= nu <= NU_MAX:
        raise ValueError(f"Student-t nu must be within [{NU_MIN}, {NU_MAX}]")
    z_min = float(ndtri(STUDENT_T_PPF_U_MIN))
    z_max = float(ndtri(1.0 - STUDENT_T_PPF_U_MIN))
    z_grid = np.linspace(z_min, z_max, STUDENT_T_PPF_GRID_SIZE, dtype=float)
    u_grid = ndtr(z_grid)
    t_grid = stdtrit(nu, u_grid)
    coefficients = np.asarray(CubicSpline(z_grid, t_grid).c, dtype=float)
    step = float(z_grid[1] - z_grid[0])
    u_probe = np.linspace(STUDENT_T_PPF_U_MIN, 1.0 - STUDENT_T_PPF_U_MIN, STUDENT_T_PPF_VALIDATION_POINTS)
    z_probe = ndtri(u_probe)
    interval = np.floor((z_probe - z_min) / step).astype(np.int64)
    interval = np.clip(interval, 0, STUDENT_T_PPF_GRID_SIZE - 2)
    dx = z_probe - (z_min + interval * step)
    approx = ((coefficients[0, interval] * dx + coefficients[1, interval]) * dx + coefficients[2, interval]) * dx + coefficients[3, interval]
    exact = stdtrit(nu, u_probe)
    max_abs_error = float(np.max(np.abs(approx - exact)))
    if not np.isfinite(max_abs_error) or max_abs_error > STUDENT_T_PPF_MAX_ABS_ERROR:
        raise RuntimeError(f"Student-t inverse-CDF spline failed validation: max_abs_error={max_abs_error:.3e}")
    return z_min, step, coefficients, max_abs_error

def _standardized_student_t_shocks(uniforms: np.ndarray, nu: float) -> tuple[np.ndarray, dict]:
    """Fast standardized t shocks; exact scipy inverse CDF is retained in both tails."""
    values = np.clip(np.asarray(uniforms, dtype=float), np.finfo(float).eps, 1.0 - np.finfo(float).eps)
    flat = values.reshape(-1)
    central = (flat >= STUDENT_T_PPF_U_MIN) & (flat <= 1.0 - STUDENT_T_PPF_U_MIN)
    quantiles = np.empty_like(flat)
    z_min, step, coefficients, max_abs_error = _student_t_ppf_table(float(nu))
    if np.any(central):
        z = ndtri(flat[central])
        interval = np.floor((z - z_min) / step).astype(np.int64)
        interval = np.clip(interval, 0, STUDENT_T_PPF_GRID_SIZE - 2)
        dx = z - (z_min + interval * step)
        quantiles[central] = ((coefficients[0, interval] * dx + coefficients[1, interval]) * dx + coefficients[2, interval]) * dx + coefficients[3, interval]
    tail = ~central
    if np.any(tail):
        quantiles[tail] = stdtrit(float(nu), flat[tail])
    standardized = quantiles.reshape(values.shape) * np.sqrt((float(nu) - 2.0) / float(nu))
    return standardized, {
        "backend": STUDENT_T_PPF_BACKEND,
        "max_abs_error": max_abs_error,
        "exact_tail_fallback_count": int(np.count_nonzero(tail))
    }



def _standardized_student_t_logpdf(z: np.ndarray, nu: float) -> np.ndarray:
    """Log density of Student-t innovations rescaled to unit variance."""
    if not np.isfinite(nu) or nu <= 2.0:
        raise ValueError("Student-t degrees of freedom must be > 2")
    values = np.asarray(z, dtype=float)
    constant = (
        gammaln((nu + 1.0) / 2.0)
        - gammaln(nu / 2.0)
        - 0.5 * np.log((nu - 2.0) * np.pi)
    )
    return constant - ((nu + 1.0) / 2.0) * np.log1p(
        np.square(values) / (nu - 2.0)
    )


def _student_t_nll(
    returns_matrix: np.ndarray,
    valid_matrix: np.ndarray,
    asset_codes: np.ndarray,
    omega: float,
    alpha: float,
    beta: float,
    nu: float,
    initial_variance: float,
    squared_returns: np.ndarray | None = None,
) -> float:
    """Equal-weighted mean Student-t negative log likelihood across active assets."""
    if (
        omega <= 0 or alpha < 0 or beta < 0 or alpha + beta >= 1
        or nu <= 2 or initial_variance <= 0
    ):
        return 1e15

    squared = np.square(returns_matrix) if squared_returns is None else squared_returns
    innovations = np.empty_like(returns_matrix)
    innovations[:, 0] = initial_variance
    if returns_matrix.shape[1] > 1:
        innovations[:, 1:] = omega + alpha * squared[:, :-1]
    variance_full = _filter_variance_matrix(innovations, beta)
    variance = np.maximum(variance_full[:, 1:], 1e-14)
    actual = returns_matrix[:, 1:]
    mask = valid_matrix[:, 1:]
    standardized = actual / np.sqrt(variance)
    log_density = _standardized_student_t_logpdf(standardized, nu)
    losses = 0.5 * np.log(variance) - log_density
    segment_sums = np.sum(np.where(mask, losses, 0.0), axis=1)
    segment_counts = mask.sum(axis=1)
    asset_sums = np.bincount(
        asset_codes, weights=segment_sums, minlength=len(ASSET_IDS)
    )
    asset_counts = np.bincount(
        asset_codes, weights=segment_counts, minlength=len(ASSET_IDS)
    )
    active = asset_counts > 0
    if not active.any():
        return 1e15
    value = float(np.mean(asset_sums[active] / asset_counts[active]))
    return value if np.isfinite(value) else 1e15


def _filter_variance_matrix(innovations: np.ndarray, beta: float) -> np.ndarray:
    """Vectorized scalar GARCH recursion without changing H3-B timing."""
    return lfilter([1.0], [1.0, -beta], innovations, axis=1)


def fit_student_t_garch_fold(
    series: dict[str, InstrumentSeries],
    fold_start,
) -> dict:
    """Fit pooled Student-t GARCH with H3-B's pooled initialization and variance recursion.

    Each instrument's finite sequences remain separate. The likelihood averages
    each active instrument's mean negative log likelihood with equal instrument
    weight, matching the weighting convention of the Gaussian H3-B fit.
    """
    cutoff = np.datetime64(pd.Timestamp(fold_start).date(), "D")
    samples: dict[str, list[np.ndarray]] = {}
    segment_rows: list[np.ndarray] = []
    segment_assets: list[int] = []
    all_values: list[np.ndarray] = []

    for asset_index, iid in enumerate(ASSET_IDS):
        instrument = series[iid]
        segments = _finite_segments(instrument.returns[instrument.dates < cutoff])
        samples[iid] = segments
        for segment in segments:
            if len(segment) >= 2:
                segment_rows.append(segment)
                segment_assets.append(asset_index)
        all_values.extend(segment for segment in segments if len(segment))

    if not all_values:
        return {"status": "NO_TRAIN_RETURNS"}
    pooled = np.concatenate(all_values)
    if len(pooled) < MIN_TRAIN_RETURNS or not np.isfinite(pooled).all():
        return {
            "status": "INSUFFICIENT_TRAIN_RETURNS",
            "n_returns": int(len(pooled)),
        }
    if not segment_rows:
        return {"status": "INSUFFICIENT_TRAIN_SEGMENTS", "n_returns": int(len(pooled))}

    asset_variances = [
        float(np.mean(np.square(np.concatenate(samples[iid]))))
        for iid in ASSET_IDS if samples[iid]
    ]
    initial_variance = max(float(np.mean(asset_variances)), 1e-12)
    max_length = max(map(len, segment_rows))
    returns_matrix = np.zeros((len(segment_rows), max_length), dtype=float)
    valid_matrix = np.zeros((len(segment_rows), max_length), dtype=bool)
    for row_index, segment in enumerate(segment_rows):
        returns_matrix[row_index, :len(segment)] = segment
        valid_matrix[row_index, :len(segment)] = True
    asset_codes = np.asarray(segment_assets, dtype=int)
    scale = initial_variance
    squared_returns = np.square(returns_matrix)

    def objective(parameters: np.ndarray) -> float:
        omega, alpha, beta, nu = map(float, parameters)
        return _student_t_nll(
            returns_matrix, valid_matrix, asset_codes,
            omega, alpha, beta, nu, initial_variance, squared_returns,
        )

    x0 = np.asarray([max(scale * 0.05, 1e-12), 0.05, 0.90, 8.0])
    bounds = [
        (max(scale * 1e-8, 1e-14), max(scale * 2.0, 1e-10)),
        (1e-6, 0.5),
        (1e-6, 0.998),
        (NU_MIN, NU_MAX),
    ]
    result = minimize(
        objective,
        x0,
        method="SLSQP",
        bounds=bounds,
        constraints=[{
            "type": "ineq",
            "fun": lambda p: 0.999 - p[1] - p[2],
        }],
        options={"maxiter": 400, "ftol": 1e-9},
    )
    if not result.success or not np.isfinite(result.fun):
        return {
            "status": "STUDENT_T_GARCH_OPTIMIZATION_FAILED",
            "optimizer_message": str(result.message),
            "n_returns": int(len(pooled)),
            "initial_variance": initial_variance,
            "iterations": int(getattr(result, "nit", 0)),
        }

    omega, alpha, beta, nu = map(float, result.x)
    return {
        "status": "OK",
        "omega": omega,
        "alpha": alpha,
        "beta": beta,
        "nu": nu,
        "nu_at_lower_bound": bool(np.isclose(nu, NU_MIN, rtol=0.0, atol=1e-5)),
        "nu_at_upper_bound": bool(np.isclose(nu, NU_MAX, rtol=0.0, atol=1e-3)),
        "initial_variance": initial_variance,
        "n_returns": int(len(pooled)),
        "n_instruments": int(sum(bool(samples[iid]) for iid in ASSET_IDS)),
        "objective": float(result.fun),
        "iterations": int(result.nit),
        "parameterization": "pooled_omega_alpha_beta_shared_nu_standardized_student_t",
    }


def _stable_seed(seed: int, instrument_id: str, decision_date) -> int:
    payload = f"{seed}|{instrument_id}|{str(decision_date)}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little") % (2**32)


def student_t_garch_path_forecasts(
    returns: np.ndarray,
    params: dict,
    horizons: Iterable[int] = HORIZONS,
    *,
    n_paths: int = DEFAULT_PATHS,
    n_batches: int = DEFAULT_BATCHES,
    seed: int = DEFAULT_SEED,
    alpha: float = TAIL_ALPHA,
) -> dict[int, dict]:
    """Simulate conditional pooled Student-t GARCH paths for cumulative H returns."""
    requested = tuple(sorted(set(int(h) for h in horizons)))
    if not requested or requested[0] <= 0:
        raise ValueError("horizons must contain positive integers")
    if n_paths < 2_000 or n_batches < 2 or n_paths % n_batches:
        raise ValueError("n_paths must be >= 2,000 and divisible by n_batches")
    if n_paths // n_batches < 500:
        raise ValueError("each Monte Carlo batch must contain at least 500 paths")
    if not 0.0 < alpha < 0.5:
        raise ValueError("alpha must be between 0 and 0.5")
    if params.get("status") != "OK":
        status = params.get("status", "STUDENT_T_GARCH_UNAVAILABLE")
        return {
            h: {
                "status": status, "horizon": h,
                "var_lower": np.nan, "es_lower": np.nan,
                "mc_se_var": np.nan, "mc_se_es": np.nan,
            }
            for h in requested
        }

    segments = _finite_segments(np.asarray(returns, dtype=float))
    if not segments:
        return {
            h: {
                "status": "NO_VALID_RETURN_HISTORY", "horizon": h,
                "var_lower": np.nan, "es_lower": np.nan,
                "mc_se_var": np.nan, "mc_se_es": np.nan,
            }
            for h in requested
        }

    omega = float(params["omega"])
    alpha_g = float(params["alpha"])
    beta = float(params["beta"])
    nu = float(params["nu"])
    initial_variance = float(params["initial_variance"])
    if (
        not np.isfinite([omega, alpha_g, beta, nu, initial_variance]).all()
        or omega <= 0 or alpha_g < 0 or beta < 0
        or alpha_g + beta >= 1 or nu <= 2 or initial_variance <= 0
    ):
        raise ValueError("invalid pooled Student-t GARCH parameters")

    last_segment = segments[-1]
    filtered = _garch_filter(last_segment, omega, alpha_g, beta, initial_variance)
    if not len(filtered) or not np.isfinite(filtered[-1]) or filtered[-1] <= 0:
        return {
            h: {
                "status": "STUDENT_T_GARCH_FILTER_FAILED", "horizon": h,
                "var_lower": np.nan, "es_lower": np.nan,
                "mc_se_var": np.nan, "mc_se_es": np.nan,
            }
            for h in requested
        }

    next_variance = (
        omega + alpha_g * float(last_segment[-1]) ** 2 + beta * float(filtered[-1])
    )
    if not np.isfinite(next_variance) or next_variance <= 0:
        return {
            h: {
                "status": "STUDENT_T_GARCH_FORECAST_VARIANCE_INVALID",
                "horizon": h, "var_lower": np.nan, "es_lower": np.nan,
                "mc_se_var": np.nan, "mc_se_es": np.nan,
            }
            for h in requested
        }

    max_horizon = requested[-1]
    batch_size = n_paths // n_batches
    cumulative = {h: np.empty(n_paths, dtype=float) for h in requested}
    batch_var = {h: [] for h in requested}
    batch_es = {h: [] for h in requested}
    path_offset = 0
    transform_tail_fallback_count = 0
    transform_max_abs_error = np.nan
    uniform_batches = _sobol_uniform_batches(seed, max_horizon, batch_size, n_batches)

    for uniforms in uniform_batches:
        shocks, transform_diagnostics = _standardized_student_t_shocks(uniforms, nu)
        transform_max_abs_error = transform_diagnostics["max_abs_error"]
        transform_tail_fallback_count += transform_diagnostics["exact_tail_fallback_count"]
        batch_sums = _garch_path_sums(
            shocks, next_variance, omega, alpha_g, beta, requested
        )

        for horizon_index, horizon in enumerate(requested):
            values = batch_sums[horizon_index]
            start, end = path_offset, path_offset + batch_size
            cumulative[horizon][start:end] = values
            q = float(np.quantile(values, alpha, method="linear"))
            batch_var[horizon].append(q)
            batch_es[horizon].append(float(np.mean(values[values <= q])))
        path_offset += batch_size

    output = {}
    for horizon in requested:
        values = cumulative[horizon]
        q = float(np.quantile(values, alpha, method="linear"))
        tail = values[values <= q]
        batch_q = np.asarray(batch_var[horizon], dtype=float)
        batch_e = np.asarray(batch_es[horizon], dtype=float)
        output[horizon] = {
            "status": "OK",
            "horizon": int(horizon),
            "var_lower": q,
            "es_lower": float(np.mean(tail)),
            "forecast_variance": float(np.var(values, ddof=1)),
            "forecast_scale": float(np.std(values, ddof=1)),
            "mc_se_var": float(np.std(batch_q, ddof=1) / np.sqrt(n_batches)),
            "mc_se_es": float(np.std(batch_e, ddof=1) / np.sqrt(n_batches)),
            "mc_paths": int(n_paths),
            "mc_batches": int(n_batches),
            "mc_method": "RANDOMIZED_SCRAMBLED_SOBOL",
            "innovation_transform_backend": STUDENT_T_PPF_BACKEND,
            "innovation_transform_max_abs_error": float(transform_max_abs_error),
            "innovation_transform_exact_tail_fallback_count": int(transform_tail_fallback_count),
            "mc_tail_paths": int(len(tail)),
            "initial_forecast_variance": float(next_variance),
            "nu": nu,
            "simulation_seed": int(seed),
        }
    return output


def forecast_origin_student_t(
    series: dict[str, InstrumentSeries],
    instrument_id: str,
    source_close_date,
    decision_date,
    params: dict,
    *,
    horizons: Iterable[int] = HORIZONS,
    n_paths: int = DEFAULT_PATHS,
    n_batches: int = DEFAULT_BATCHES,
    seed: int = DEFAULT_SEED,
) -> list[dict]:
    """Build Student-t GARCH forecasts for a single point-in-time origin."""
    if instrument_id not in series:
        raise KeyError(f"unknown instrument_id: {instrument_id}")
    history = _history_for_forecast(
        series[instrument_id], source_close_date, rolling_years=None
    )
    origin_seed = _stable_seed(seed, instrument_id, decision_date)
    forecasts = student_t_garch_path_forecasts(
        history, params, horizons, n_paths=n_paths,
        n_batches=n_batches, seed=origin_seed,
    )
    rows = []
    for horizon, result in forecasts.items():
        rows.append({
            "decision_date": decision_date,
            "source_close_date": source_close_date,
            "instrument_id": instrument_id,
            "horizon": horizon,
            "model": "STUDENT_T_GARCH_1_1",
            **result,
        })
    return rows
