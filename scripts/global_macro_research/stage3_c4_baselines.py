from __future__ import annotations

import hashlib
from typing import Iterable

import numpy as np
from functools import lru_cache

from scipy.special import ndtri
from scipy.stats import qmc, norm

from scripts.global_macro_research.stage3_c4_common import (
    HORIZONS,
    _pooled_initial_variance,
)
from scripts.global_macro_research.volatility.data import InstrumentSeries
from scripts.global_macro_research.volatility.h3b import (
    _ewma_forecast,
    _finite_segments,
    _fit_pooled_garch,
    _garch_filter,
    _history_for_forecast,
)

TAIL_ALPHA = 0.05
# Randomized quasi-Monte Carlo: 20 independent scrambled Sobol replicates x 2,048 paths.
# Fixed total: 40,960 paths/origin; every replicate is a power-of-two net.
DEFAULT_BATCHES = 20
DEFAULT_PATHS = 40_960
DEFAULT_SEED = 29


@lru_cache(maxsize=2)
def _sobol_uniform_batches(seed: int, dimension: int, batch_size: int, n_batches: int):
    """Return deterministic independent scrambled Sobol replicates for one origin."""
    if dimension < 1 or batch_size < 1 or n_batches < 1:
        raise ValueError("Sobol dimensions, batch size and batch count must be positive")
    batches = []
    for batch_index in range(int(n_batches)):
        batch_seed = (int(seed) + 0x9E3779B9 * (batch_index + 1)) % (2**32)
        engine = qmc.Sobol(d=int(dimension), scramble=True, seed=batch_seed)
        exponent = int(np.ceil(np.log2(batch_size)))
        batches.append(engine.random_base2(m=exponent)[:batch_size])
    return tuple(batches)


# Numba is optional; the vectorized NumPy path remains the portable fallback.
try:
    from numba import njit
except ImportError:  # pragma: no cover - optional acceleration dependency
    njit = None


if njit is not None:
    @njit(cache=True)
    def _garch_path_sums_numba(shocks, initial_variance, omega, alpha_g, beta, horizons):
        """Compiled scalar GARCH recursion; one output row per requested horizon."""
        n_paths, max_horizon = shocks.shape
        output = np.empty((len(horizons), n_paths), dtype=np.float64)
        for path_index in range(n_paths):
            variance = initial_variance
            cumulative_return = 0.0
            horizon_index = 0
            for step in range(max_horizon):
                simulated_return = np.sqrt(variance) * shocks[path_index, step]
                cumulative_return += simulated_return
                variance = omega + alpha_g * simulated_return * simulated_return + beta * variance
                if horizon_index < len(horizons) and step + 1 == horizons[horizon_index]:
                    output[horizon_index, path_index] = cumulative_return
                    horizon_index += 1
        return output
else:
    _garch_path_sums_numba = None


GARCH_KERNEL_BACKEND = "NUMBA" if _garch_path_sums_numba is not None else "NUMPY"


def _garch_path_sums(shocks, initial_variance, omega, alpha_g, beta, horizons):
    """Return cumulative simulated returns at requested horizons (H × paths)."""
    requested = np.asarray(tuple(int(h) for h in horizons), dtype=np.int64)
    if _garch_path_sums_numba is not None:
        return _garch_path_sums_numba(
            np.ascontiguousarray(shocks, dtype=np.float64),
            float(initial_variance), float(omega), float(alpha_g), float(beta), requested,
        )
    variance = np.full(shocks.shape[0], initial_variance, dtype=float)
    path_sum = np.zeros(shocks.shape[0], dtype=float)
    output = np.empty((len(requested), shocks.shape[0]), dtype=float)
    horizon_index = 0
    for step in range(1, shocks.shape[1] + 1):
        simulated_return = np.sqrt(variance) * shocks[:, step - 1]
        path_sum += simulated_return
        variance = omega + alpha_g * np.square(simulated_return) + beta * variance
        if horizon_index < len(requested) and step == requested[horizon_index]:
            output[horizon_index] = path_sum
            horizon_index += 1
    return output


def _normal_var_es(scale: float, alpha: float = TAIL_ALPHA) -> tuple[float, float]:
    """Return lower-tail return VaR and ES for N(0, scale**2)."""
    if not np.isfinite(scale) or scale <= 0:
        return np.nan, np.nan
    z = float(norm.ppf(alpha))
    var = scale * z
    es = -scale * float(norm.pdf(z)) / alpha
    return float(var), float(es)


def ewma_gaussian_forecast(
    returns: np.ndarray,
    initial_variance: float,
    horizon: int,
    alpha: float = TAIL_ALPHA,
) -> dict:
    """H3-B EWMA(0.94) variance forecast translated into Gaussian VaR/ES."""
    if horizon <= 0:
        raise ValueError("horizon must be positive")
    variance, status = _ewma_forecast(returns, initial_variance, horizon)
    if status != "OK":
        return {
            "status": status,
            "horizon": int(horizon),
            "forecast_variance": np.nan,
            "forecast_scale": np.nan,
            "var_lower": np.nan,
            "es_lower": np.nan,
        }
    scale = float(np.sqrt(max(variance, 0.0)))
    var, es = _normal_var_es(scale, alpha)
    return {
        "status": "OK",
        "horizon": int(horizon),
        "forecast_variance": float(variance),
        "forecast_scale": scale,
        "var_lower": var,
        "es_lower": es,
    }


def fit_gaussian_garch_fold(
    series: dict[str, InstrumentSeries],
    fold_start,
) -> dict:
    """Fit the unchanged H3-B pooled Gaussian GARCH on an expanding raw-return history."""
    return _fit_pooled_garch(series, fold_start, rolling_years=None)


def _stable_origin_seed(seed: int, instrument_id: str, decision_date) -> int:
    payload = f"{seed}|{instrument_id}|{str(decision_date)}".encode("utf-8")
    digest = hashlib.sha256(payload).digest()
    return int.from_bytes(digest[:8], "little", signed=False) % (2**32)


def gaussian_garch_path_forecasts(
    returns: np.ndarray,
    params: dict,
    horizons: Iterable[int] = HORIZONS,
    *,
    n_paths: int = DEFAULT_PATHS,
    n_batches: int = DEFAULT_BATCHES,
    seed: int = DEFAULT_SEED,
    alpha: float = TAIL_ALPHA,
) -> dict[int, dict]:
    """Simulate conditional Gaussian GARCH paths and estimate lower-tail VaR/ES.

    The same simulated path supplies every requested horizon, preserving the
    nested H5/H20 relationship. Batch dispersion is reported as a Monte Carlo
    numerical-error diagnostic, not as statistical forecast uncertainty.
    """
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
        status = params.get("status", "GARCH_UNAVAILABLE")
        return {
            h: {
                "status": status,
                "horizon": h,
                "var_lower": np.nan,
                "es_lower": np.nan,
                "mc_se_var": np.nan,
                "mc_se_es": np.nan,
            }
            for h in requested
        }

    segments = _finite_segments(np.asarray(returns, dtype=float))
    if not segments:
        return {
            h: {
                "status": "NO_VALID_RETURN_HISTORY",
                "horizon": h,
                "var_lower": np.nan,
                "es_lower": np.nan,
                "mc_se_var": np.nan,
                "mc_se_es": np.nan,
            }
            for h in requested
        }

    omega = float(params["omega"])
    alpha_g = float(params["alpha"])
    beta = float(params["beta"])
    initial_variance = float(params["initial_variance"])
    if (
        not np.isfinite([omega, alpha_g, beta, initial_variance]).all()
        or omega <= 0
        or alpha_g < 0
        or beta < 0
        or alpha_g + beta >= 1
        or initial_variance <= 0
    ):
        raise ValueError("invalid Gaussian GARCH parameters")

    last_segment = segments[-1]
    filtered = _garch_filter(
        last_segment, omega, alpha_g, beta, initial_variance
    )
    if not len(filtered) or not np.isfinite(filtered[-1]) or filtered[-1] <= 0:
        return {
            h: {
                "status": "GARCH_FILTER_FAILED",
                "horizon": h,
                "var_lower": np.nan,
                "es_lower": np.nan,
                "mc_se_var": np.nan,
                "mc_se_es": np.nan,
            }
            for h in requested
        }

    next_variance = (
        omega
        + alpha_g * float(last_segment[-1]) ** 2
        + beta * float(filtered[-1])
    )
    if not np.isfinite(next_variance) or next_variance <= 0:
        return {
            h: {
                "status": "GARCH_FORECAST_VARIANCE_INVALID",
                "horizon": h,
                "var_lower": np.nan,
                "es_lower": np.nan,
                "mc_se_var": np.nan,
                "mc_se_es": np.nan,
            }
            for h in requested
        }

    max_horizon = requested[-1]
    cumulative = {h: np.empty(n_paths, dtype=float) for h in requested}
    batch_var: dict[int, list[float]] = {h: [] for h in requested}
    batch_es: dict[int, list[float]] = {h: [] for h in requested}
    batch_size = n_paths // n_batches
    path_offset = 0
    uniform_batches = _sobol_uniform_batches(seed, max_horizon, batch_size, n_batches)

    for uniforms in uniform_batches:
        # Student-t uses the same Sobol uniforms through its own inverse CDF.
        shocks = ndtri(np.clip(uniforms, np.finfo(float).eps, 1.0 - np.finfo(float).eps))
        batch_sums = _garch_path_sums(
            shocks, next_variance, omega, alpha_g, beta, requested
        )

        for horizon_index, horizon in enumerate(requested):
            values = batch_sums[horizon_index]
            start, end = path_offset, path_offset + batch_size
            cumulative[horizon][start:end] = values
            q = float(np.quantile(values, alpha, method="linear"))
            tail = values[values <= q]
            batch_var[horizon].append(q)
            batch_es[horizon].append(float(np.mean(tail)))
        path_offset += batch_size

    output: dict[int, dict] = {}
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
            "mc_tail_paths": int(len(tail)),
            "initial_forecast_variance": float(next_variance),
            "simulation_seed": int(seed),
        }
    return output


def forecast_origin_baselines(
    series: dict[str, InstrumentSeries],
    instrument_id: str,
    source_close_date,
    decision_date,
    fold_start,
    garch_params: dict,
    *,
    horizons: Iterable[int] = HORIZONS,
    n_paths: int = DEFAULT_PATHS,
    n_batches: int = DEFAULT_BATCHES,
    seed: int = DEFAULT_SEED,
) -> list[dict]:
    """Return EWMA-Gaussian and Gaussian-GARCH VaR/ES forecasts for one PIT origin."""
    if instrument_id not in series:
        raise KeyError(f"unknown instrument_id: {instrument_id}")
    requested = tuple(sorted(set(int(h) for h in horizons)))
    history = _history_for_forecast(
        series[instrument_id], source_close_date, rolling_years=None
    )
    initial_variance = _pooled_initial_variance(series, fold_start)
    ewma_rows = {
        h: ewma_gaussian_forecast(history, initial_variance, h) for h in requested
    }

    origin_seed = _stable_origin_seed(seed, instrument_id, decision_date)
    garch_rows = gaussian_garch_path_forecasts(
        history,
        garch_params,
        requested,
        n_paths=n_paths,
        n_batches=n_batches,
        seed=origin_seed,
    )

    rows = []
    for horizon in requested:
        common = {
            "decision_date": decision_date,
            "source_close_date": source_close_date,
            "instrument_id": instrument_id,
            "horizon": horizon,
        }
        rows.append({
            **common,
            "model": "EWMA_GAUSSIAN",
            **ewma_rows[horizon],
        })
        rows.append({
            **common,
            "model": "GAUSSIAN_GARCH_1_1",
            **garch_rows[horizon],
        })
    return rows
