from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import nullcontext
import os
import time
from typing import Any

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage3_c4_baselines import (
    DEFAULT_BATCHES,
    DEFAULT_PATHS,
    DEFAULT_SEED,
    GARCH_KERNEL_BACKEND,
    ewma_gaussian_forecast,
    fit_gaussian_garch_fold,
    gaussian_garch_path_forecasts,
    _stable_origin_seed,
)
from scripts.global_macro_research.stage3_c4_common import (
    HORIZONS,
    _pooled_initial_variance,
)
from scripts.global_macro_research.stage3_c4_qr_pot import (
    FEATURE_COLUMNS,
    fit_origin_models,
    forecast_origin_models,
)
from scripts.global_macro_research.stage3_c4_student_t import (
    fit_student_t_garch_fold,
    student_t_garch_path_forecasts,
    _stable_seed,
)
from scripts.global_macro_research.volatility.data import ASSET_IDS, InstrumentSeries
from scripts.global_macro_research.volatility.h3b import _history_for_forecast

try:
    from threadpoolctl import threadpool_limits
except ImportError:  # pragma: no cover - depends on local numerical stack
    threadpool_limits = None

MAX_WORKERS = 5
MODEL_IDS = (
    "EWMA_GAUSSIAN",
    "GAUSSIAN_GARCH_1_1",
    "STUDENT_T_GARCH_1_1",
    "QUANTILE_REGRESSION",
    "POT_GPD",
)
MODULE_ID = "C4_MARGINAL_TAIL_RISK"
MODULE_VERSION = "1.0"

# Populated once per process by ProcessPoolExecutor.initializer. Fold tasks then
# carry only small fold-specific metadata instead of repeatedly pickling market data.
_WORKER_SERIES = None
_WORKER_INSTRUMENT_PANELS = None


def initialize_c4_worker(panel: pd.DataFrame, series: dict[str, InstrumentSeries]) -> None:
    """Install immutable C4 market inputs once in each worker process."""
    global _WORKER_SERIES, _WORKER_INSTRUMENT_PANELS
    _WORKER_SERIES = series
    _WORKER_INSTRUMENT_PANELS = {
        iid: panel.loc[panel["instrument_id"].eq(iid)].copy()
        for iid in ASSET_IDS
    }


def prepare_shared_fold_parameters(
    series: dict[str, InstrumentSeries],
    fold_start,
) -> dict[str, Any]:
    """Fit each pooled GARCH family once per fold in the parent/orchestrator."""
    if threadpool_limits is None:
        raise RuntimeError(
            "threadpoolctl is required to enforce the C4 five-process/one-thread CPU budget"
        )
    fit_timings = {}
    with threadpool_limits(limits=1):
        started = time.perf_counter()
        initial_variance = _pooled_initial_variance(series, pd.Timestamp(fold_start))
        fit_timings["initial_variance"] = time.perf_counter() - started
        started = time.perf_counter()
        gaussian = fit_gaussian_garch_fold(series, fold_start)
        fit_timings["gaussian_garch"] = time.perf_counter() - started
        started = time.perf_counter()
        student_t = fit_student_t_garch_fold(series, fold_start)
        fit_timings["student_t_garch"] = time.perf_counter() - started
    fit_timings["total"] = float(sum(fit_timings.values()))
    return {
        "fold_start": pd.Timestamp(fold_start),
        "initial_variance": initial_variance,
        "gaussian_garch": gaussian,
        "student_t_garch": student_t,
        "fit_timings_seconds": fit_timings,
    }


def apply_mc_precision_gate(
    forecast: dict[str, Any],
    ewma_reference_scale: float,
    *,
    n_paths: int,
    n_batches: int,
) -> dict[str, Any]:
    """Apply the frozen C4.4 MC precision rule without retrying or changing path count."""
    result = dict(forecast)
    if result.get("status") != "OK":
        return result
    try:
        reference = float(ewma_reference_scale)
    except (TypeError, ValueError):
        reference = np.nan
    try:
        se_var = float(result.get("mc_se_var", np.nan))
    except (TypeError, ValueError):
        se_var = np.nan
    try:
        se_es = float(result.get("mc_se_es", np.nan))
    except (TypeError, ValueError):
        se_es = np.nan
    try:
        paths_ok = (
            int(result.get("mc_paths", 0)) == int(n_paths)
            and int(result.get("mc_batches", 0)) == int(n_batches)
        )
    except (TypeError, ValueError):
        paths_ok = False
    precision_ok = (
        np.isfinite(reference) and reference > 0.0
        and np.isfinite(se_var) and np.isfinite(se_es)
        and se_var <= 0.01 * reference
        and se_es <= 0.02 * reference
    )
    result["mc_reference_ewma_scale"] = reference
    result["mc_var_tolerance"] = 0.01 * reference if np.isfinite(reference) else np.nan
    result["mc_es_tolerance"] = 0.02 * reference if np.isfinite(reference) else np.nan
    result["mc_precision_pass"] = bool(paths_ok and precision_ok)
    if not result["mc_precision_pass"]:
        result["raw_simulation_status"] = result["status"]
        result["status"] = "INSUFFICIENT_MC_PRECISION"
    return result


def _instrument_fold_worker(payload: dict[str, Any]) -> dict[str, Any]:
    """Compute one instrument's five model families and both horizons for one fold."""
    started = time.monotonic_ns()
    instrument_id = payload["instrument_id"]
    if _WORKER_SERIES is None or _WORKER_INSTRUMENT_PANELS is None:
        raise RuntimeError("C4 worker market inputs were not initialized")
    instrument: InstrumentSeries = _WORKER_SERIES[instrument_id]
    instrument_panel: pd.DataFrame = _WORKER_INSTRUMENT_PANELS[instrument_id]
    fold_start = pd.Timestamp(payload["fold_start"])
    shared = payload["shared"]
    simulation = payload["simulation"]

    def calculate() -> tuple[list[dict], dict[str, float]]:
        timings = {name: 0.0 for name in (
            "qr_pot_fit", "history", "ewma", "gaussian_garch",
            "student_t_garch", "qr_pot_forecast",
        )}
        stage_started = time.perf_counter()
        fitted_c43 = fit_origin_models(instrument_panel, instrument_id, fold_start)
        timings["qr_pot_fit"] += time.perf_counter() - stage_started
        month_mask = instrument_panel["decision_date"].dt.to_period("M").eq(fold_start.to_period("M"))
        origins = instrument_panel.loc[month_mask].sort_values("decision_date")
        records: list[dict] = []

        for origin in origins.itertuples(index=False):
            decision_date = pd.Timestamp(origin.decision_date)
            source_close_date = origin.source_close_date
            common = {
                "decision_date": decision_date,
                "source_close_date": source_close_date,
                "fold_start": fold_start,
                "instrument_id": instrument_id,
            }
            if pd.isna(source_close_date):
                for horizon in HORIZONS:
                    for model_id in MODEL_IDS:
                        records.append({
                            **common, "horizon": int(horizon), "model": model_id,
                            "status": "NO_SOURCE_CLOSE", "var_lower": np.nan, "es_lower": np.nan,
                        })
                continue
            stage_started = time.perf_counter()
            history = _history_for_forecast(
                instrument, source_close_date, rolling_years=None
            )
            timings["history"] += time.perf_counter() - stage_started
            seed = _stable_origin_seed(
                simulation["seed"], instrument_id, decision_date
            )
            stage_started = time.perf_counter()
            ewma = {
                horizon: ewma_gaussian_forecast(
                    history, shared["initial_variance"], horizon
                )
                for horizon in HORIZONS
            }
            timings["ewma"] += time.perf_counter() - stage_started
            stage_started = time.perf_counter()
            gaussian = gaussian_garch_path_forecasts(
                history,
                shared["gaussian_garch"],
                HORIZONS,
                n_paths=simulation["n_paths"],
                n_batches=simulation["n_batches"],
                seed=seed,
            )
            timings["gaussian_garch"] += time.perf_counter() - stage_started
            stage_started = time.perf_counter()
            student = student_t_garch_path_forecasts(
                history,
                shared["student_t_garch"],
                HORIZONS,
                n_paths=simulation["n_paths"],
                n_batches=simulation["n_batches"],
                seed=_stable_seed(simulation["seed"], instrument_id, decision_date),
            )
            timings["student_t_garch"] += time.perf_counter() - stage_started
            # C4.4 fixed Monte Carlo precision gate. No adaptive rerun is permitted.
            for horizon in HORIZONS:
                reference_scale = float(ewma[horizon].get("forecast_scale", np.nan))
                gaussian[horizon] = apply_mc_precision_gate(
                    gaussian[horizon], reference_scale,
                    n_paths=simulation["n_paths"], n_batches=simulation["n_batches"],
                )
                student[horizon] = apply_mc_precision_gate(
                    student[horizon], reference_scale,
                    n_paths=simulation["n_paths"], n_batches=simulation["n_batches"],
                )
            for horizon in HORIZONS:
                for model_id, forecast in (
                    ("EWMA_GAUSSIAN", ewma[horizon]),
                    ("GAUSSIAN_GARCH_1_1", gaussian[horizon]),
                    ("STUDENT_T_GARCH_1_1", student[horizon]),
                ):
                    records.append({
                        **common,
                        "horizon": int(horizon),
                        "model": model_id,
                        **forecast,
                    })
            stage_started = time.perf_counter()
            records.extend(
                forecast_origin_models(
                    instrument_panel,
                    instrument_id,
                    decision_date,
                    fitted_c43,
                    origin_values=origin._asdict(),
                )
            )
            timings["qr_pot_forecast"] += time.perf_counter() - stage_started
        return records, timings

    context = threadpool_limits(limits=1) if threadpool_limits is not None else nullcontext()
    with context:
        records, stage_timings = calculate()
    ended = time.monotonic_ns()
    return {
        "instrument_id": instrument_id,
        "worker_pid": os.getpid(),
        "worker_started_ns": started,
        "worker_ended_ns": ended,
        "inner_thread_limit": 1 if threadpool_limits is not None else None,
        "stage_timings_seconds": stage_timings,
        "records": records,
    }


def _peak_concurrency(worker_results: list[dict]) -> int:
    events: list[tuple[int, int]] = []
    for result in worker_results:
        if result.get("worker_pid") is None:
            continue
        events.append((int(result["worker_started_ns"]), 1))
        events.append((int(result["worker_ended_ns"]), -1))
    # End events sort before start events at an identical timestamp.
    events.sort(key=lambda item: (item[0], item[1]))
    active = peak = 0
    for _, delta in events:
        active += delta
        peak = max(peak, active)
    return int(peak)


def run_c4_fold_workers(
    panel: pd.DataFrame,
    series: dict[str, InstrumentSeries],
    fold_start,
    shared_parameters: dict[str, Any],
    *,
    max_workers: int = MAX_WORKERS,
    n_paths: int = DEFAULT_PATHS,
    n_batches: int = DEFAULT_BATCHES,
    seed: int = DEFAULT_SEED,
    executor=None,
) -> tuple[list[dict], dict[str, Any]]:
    """Run ten instrument tasks; reuse a caller-owned pool when supplied."""
    if max_workers < 1 or max_workers > MAX_WORKERS:
        raise ValueError(f"max_workers must be between 1 and {MAX_WORKERS}")
    if threadpool_limits is None:
        raise RuntimeError(
            "threadpoolctl is required to enforce the C4 five-process/one-thread CPU budget"
        )
    if set(series) != set(ASSET_IDS):
        raise ValueError("C4 worker registry must contain exactly the fixed ten instruments")
    fold_start = pd.Timestamp(fold_start)
    simulation = {
        "n_paths": int(n_paths),
        "n_batches": int(n_batches),
        "seed": int(seed),
    }
    payloads = [
        {
            "instrument_id": instrument_id,
            "fold_start": fold_start,
            "shared": shared_parameters,
            "simulation": simulation,
        }
        for instrument_id in ASSET_IDS
    ]

    results: list[dict] = []
    owns_executor = executor is None
    active_executor = executor or ProcessPoolExecutor(
        max_workers=min(int(max_workers), MAX_WORKERS),
        initializer=initialize_c4_worker,
        initargs=(panel, series),
    )
    try:
        future_payloads = {
            active_executor.submit(_instrument_fold_worker, payload): payload
            for payload in payloads
        }
        for future in as_completed(future_payloads):
            payload = future_payloads[future]
            try:
                results.append(future.result())
            except Exception as exc:
                # A failed child task is localized to its instrument; other workers still complete.
                failed_rows = []
                asset_panel = panel.loc[panel["instrument_id"].eq(payload["instrument_id"])]
                month_mask = asset_panel["decision_date"].dt.to_period("M").eq(
                    pd.Timestamp(fold_start).to_period("M")
                )
                for _, origin in asset_panel.loc[month_mask].iterrows():
                    for horizon in HORIZONS:
                        for model_id in MODEL_IDS:
                            failed_rows.append({
                                "decision_date": pd.Timestamp(origin["decision_date"]),
                                "source_close_date": origin.get("source_close_date", pd.NaT),
                                "fold_start": pd.Timestamp(fold_start),
                                "instrument_id": payload["instrument_id"],
                                "horizon": int(horizon),
                                "model": model_id,
                                "status": "WORKER_FAILED",
                                "worker_error": str(exc),
                                "var_lower": np.nan,
                                "es_lower": np.nan,
                            })
                now = time.monotonic_ns()
                results.append({
                    "instrument_id": payload["instrument_id"],
                    "worker_pid": None,
                    "worker_started_ns": now,
                    "worker_ended_ns": now,
                    "inner_thread_limit": None,
                    "records": failed_rows,
                })
    finally:
        if owns_executor:
            active_executor.shutdown(wait=True)

    rows = [row for result in results for row in result["records"]]
    metadata = {
        "configured_max_workers": int(min(int(max_workers), MAX_WORKERS)),
        "instrument_tasks_submitted": int(len(payloads)),
        "instrument_tasks_completed": int(len(results)),
        "observed_max_concurrency": _peak_concurrency(results),
        "worker_stage_timings_seconds": {
            item["instrument_id"]: item.get("stage_timings_seconds", {})
            for item in results if item.get("stage_timings_seconds") is not None
        },
        "worker_pids": sorted({
            int(item["worker_pid"]) for item in results
            if item.get("worker_pid") is not None
        }),
        "inner_thread_limit": 1,
        "cpu_budget": "at most five worker processes, one numerical-library thread per process",
        "fold_start": fold_start.isoformat(),
    }
    return rows, metadata


def _json_safe(value):
    """Normalize numpy/pandas values and non-finite floats for strict JSON output."""
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if value is pd.NaT or value is pd.NA:
        return None
    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not np.isfinite(value):
        return None
    return value


def assemble_c4_module(
    decision_date,
    rows: list[dict],
    execution_metadata: dict[str, Any] | None = None,
    *,
    execution_metadata_is_json_safe: bool = False,
) -> dict[str, Any]:
    """Assemble all instrument/model rows into one stable C4 module contract."""
    date = pd.Timestamp(decision_date)
    registry: dict[str, Any] = {
        iid: {
            "status": "NO_RESULT",
            "horizons": {
                str(h): {
                    model: {
                        "status": "NOT_RUN",
                        "var_lower": None,
                        "es_lower": None,
                    }
                    for model in MODEL_IDS
                }
                for h in HORIZONS
            },
        }
        for iid in ASSET_IDS
    }
    seen: set[tuple] = set()
    for row in rows:
        if pd.Timestamp(row["decision_date"]) != date:
            continue
        iid = row["instrument_id"]
        horizon = int(row["horizon"])
        model = row["model"]
        if iid not in registry:
            raise ValueError(f"result instrument is outside fixed C4 registry: {iid}")
        if horizon not in HORIZONS or model not in MODEL_IDS:
            raise ValueError(f"unknown C4 horizon/model: {horizon}/{model}")
        key = (date, iid, horizon, model)
        if key in seen:
            raise ValueError(f"duplicate C4 result key: {key}")
        seen.add(key)
        forecast = {
            key: value
            for key, value in row.items()
            if key not in {"decision_date", "instrument_id", "horizon", "model"}
        }
        registry[iid]["horizons"][str(horizon)][model] = _json_safe(forecast)

    for iid, instrument in registry.items():
        statuses = [
            instrument["horizons"][str(h)][model].get("status", "NOT_RUN")
            for h in HORIZONS for model in MODEL_IDS
        ]
        instrument["status"] = (
            "OK" if all(status == "OK" for status in statuses)
            else "PARTIAL" if any(status not in {"NOT_RUN", "FAILED"} for status in statuses)
            else "FAILED" if any(status == "FAILED" for status in statuses)
            else "NO_RESULT"
        )

    all_statuses = [
        registry[iid]["horizons"][str(h)][model].get("status", "NOT_RUN")
        for iid in ASSET_IDS for h in HORIZONS for model in MODEL_IDS
    ]
    module_status = (
        "OK" if all(status == "OK" for status in all_statuses)
        else "PARTIAL" if any(status != "NOT_RUN" for status in all_statuses)
        else "NO_RESULT"
    )
    return {
        "module": MODULE_ID,
        "module_version": MODULE_VERSION,
        "decision_date": date.date().isoformat(),
        "status": module_status,
        "instruments": registry,
        "selector_contract": {
            "status": "NOT_PROMOTED",
            "selected_forecasts": None,
            "reason": "C4 candidate models require completed C4.4 OOS evaluation and an explicit owner promotion decision.",
        },
        "execution": (execution_metadata or {}) if execution_metadata_is_json_safe else _json_safe(execution_metadata or {}),
    }


def assemble_c4_modules(
    rows: list[dict],
    execution_metadata: dict[str, Any] | None = None,
) -> dict[str, dict[str, Any]]:
    """Build one canonical C4 module object for each decision date in a fold."""
    dates = sorted({pd.Timestamp(row["decision_date"]) for row in rows})
    return {
        date.date().isoformat(): assemble_c4_module(date, rows, execution_metadata)
        for date in dates
    }
