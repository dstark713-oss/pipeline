from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage3_c4_baselines import (
    DEFAULT_BATCHES,
    DEFAULT_PATHS,
    DEFAULT_SEED,
    GARCH_KERNEL_BACKEND,
    _stable_origin_seed,
    _sobol_uniform_batches,
)
from scripts.global_macro_research.stage3_c4_data_gate import build as build_c4_data_gate
from scripts.global_macro_research.stage3_c4_common import (
    ASSET_IDS,
    DEFAULT_DB,
    DEFAULT_DECISION_DB,
    HORIZONS,
    ACCEPTED_TARGET_STATUSES,
    add_causal_ewma_scales,
    build_c4_target_panel,
    load_c4_inputs,
)
from scripts.global_macro_research.stage3_c4_evaluation import (
    ALPHA,
    BASELINES,
    BOOTSTRAP_BLOCK_DAYS,
    BOOTSTRAP_REPETITIONS,
    BOOTSTRAP_SEED,
    CHALLENGERS,
    MIN_POT_EXCEEDANCE_CLUSTERS,
    MODEL_IDS as EVALUATION_MODEL_IDS,
    evaluate_c4_oos,
    fz0_score,
    holm_adjust,
    pinball_loss,
)
from scripts.global_macro_research.stage3_c4_module import (
    MAX_WORKERS,
    MODEL_IDS,
    assemble_c4_module,
    initialize_c4_worker,
    prepare_shared_fold_parameters,
    run_c4_fold_workers,
)
from scripts.global_macro_research.stage3_c4_qr_pot import (
    build_c4_feature_panel,
    MIN_POT_EXCEEDANCES,
    MIN_QR_TRAIN_ROWS,
)
from scripts.global_macro_research.stage3_c4_student_t import (
    DEFAULT_BATCHES as STUDENT_DEFAULT_BATCHES,
    DEFAULT_PATHS as STUDENT_DEFAULT_PATHS,
    _stable_seed,
    STUDENT_T_PPF_BACKEND,
    STUDENT_T_PPF_MAX_ABS_ERROR,
    _student_t_ppf_table,
)

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "gm_dataset" / "stage3_c4_4"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "stage3_c4_4_oos_report.md"
FIXED_PATHS = 40_960
FIXED_BATCHES = 20
FIXED_SEED = 29
FIXED_WORKERS = 5


def _json_safe(value: Any):
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not np.isfinite(value):
        return None
    return value


def run_readiness_checks() -> dict[str, Any]:
    """Deterministic checks only; does not load SQLite or run OOS forecasts."""
    checks: dict[str, bool] = {}
    checks["garch_path_count_fixed_40960"] = DEFAULT_PATHS == FIXED_PATHS
    checks["garch_batches_fixed_20"] = DEFAULT_BATCHES == FIXED_BATCHES
    checks["student_t_paths_match_fixed_contract"] = STUDENT_DEFAULT_PATHS == FIXED_PATHS
    checks["student_t_batches_match_fixed_contract"] = STUDENT_DEFAULT_BATCHES == FIXED_BATCHES
    checks["garch_sobol_batch_size_fixed_2048"] = DEFAULT_PATHS // DEFAULT_BATCHES == 2_048
    checks["simulation_seed_fixed_29"] = DEFAULT_SEED == FIXED_SEED
    try:
        _, _, _, spline_error = _student_t_ppf_table(8.0)
        checks["student_t_ppf_spline_matches_exact"] = (
            np.isfinite(spline_error) and spline_error <= STUDENT_T_PPF_MAX_ABS_ERROR
        )
    except Exception:
        spline_error = np.inf
        checks["student_t_ppf_spline_matches_exact"] = False
    checks["sobol_replicates_are_power_of_two"] = (DEFAULT_PATHS // DEFAULT_BATCHES) == 2**11
    sobol_probe = _sobol_uniform_batches(29, 3, 8, 2)
    sobol_repeat = _sobol_uniform_batches(29, 3, 8, 2)
    checks["sobol_seed_reproducibility"] = all(
        np.array_equal(left, right) for left, right in zip(sobol_probe, sobol_repeat)
    )
    checks["sobol_replicates_use_independent_scrambles"] = not np.array_equal(
        sobol_probe[0], sobol_probe[1]
    )
    checks["sobol_uniforms_inside_open_unit_interval"] = all(
        np.all((batch > 0.0) & (batch < 1.0)) for batch in sobol_probe
    )
    checks["worker_cap_fixed_five"] = MAX_WORKERS == FIXED_WORKERS
    checks["single_canonical_model_registry"] = tuple(MODEL_IDS) == tuple(EVALUATION_MODEL_IDS)
    checks["fixed_ten_asset_registry"] = len(ASSET_IDS) == 10
    checks["fixed_horizon_registry"] = tuple(HORIZONS) == (5, 20)
    checks["comparison_family_120"] = len(CHALLENGERS) * len(BASELINES) * len(ASSET_IDS) * len(HORIZONS) == 120
    checks["calibration_family_60"] = len(CHALLENGERS) * len(ASSET_IDS) * len(HORIZONS) == 60
    checks["bootstrap_contract_fixed"] = (
        BOOTSTRAP_BLOCK_DAYS == 40
        and BOOTSTRAP_REPETITIONS == 9_999
        and BOOTSTRAP_SEED == 29
    )
    checks["estimator_guards_preserved"] = MIN_QR_TRAIN_ROWS == 100 and MIN_POT_EXCEEDANCES == 30
    checks["pot_oos_cluster_minimum_fixed_20"] = MIN_POT_EXCEEDANCE_CLUSTERS == 20
    checks["gaussian_student_seed_contract_matches"] = (
        _stable_origin_seed(29, "IMOEX", pd.Timestamp("2025-01-02"))
        == _stable_seed(29, "IMOEX", pd.Timestamp("2025-01-02"))
    )
    checks["threadpoolctl_available"] = __import__(
        "scripts.global_macro_research.stage3_c4_module",
        fromlist=["threadpool_limits"],
    ).threadpool_limits is not None

    # Synthetic score sanity checks are independent of any market data.
    checks["pinball_positive_loss_sanity"] = bool(
        np.isclose(pinball_loss(np.asarray([2.0]), np.asarray([1.0]))[0], 0.95)
    )
    checks["fz0_finite_sanity"] = bool(
        np.isfinite(fz0_score(np.asarray([2.0]), np.asarray([1.0]), np.asarray([1.5]))[0])
    )
    checks["holm_fixed_family_sanity"] = bool(
        len(holm_adjust(np.ones(120))) == 120
        and np.allclose(holm_adjust(np.ones(120)), 1.0)
    )
    return {
        "status": "PASS" if all(checks.values()) else "BLOCKED",
        "checks": checks,
        "simulation": {
            "method": "RANDOMIZED_SCRAMBLED_SOBOL",
            "garch_recursion_backend": GARCH_KERNEL_BACKEND,
            "student_t_inverse_cdf_backend": STUDENT_T_PPF_BACKEND,
        "student_t_inverse_cdf_max_abs_error": float(transform_errors.max()) if len(transform_errors) else None,
            "student_t_inverse_cdf_max_abs_error": float(spline_error),
            "paths_per_origin": FIXED_PATHS,
            "batches": FIXED_BATCHES,
            "paths_per_batch": FIXED_PATHS // FIXED_BATCHES,
            "seed": FIXED_SEED,
        },
        "cpu": {"max_worker_processes": FIXED_WORKERS, "inner_threads_per_process": 1},
        "families": {"paired_comparisons": 120, "calibration_checks": 60},
        "note": "Readiness only. No SQLite data is loaded, no GARCH paths are simulated and no OOS result is produced.",
    }


def _build_target_lookup(panel: pd.DataFrame) -> pd.DataFrame:
    key_columns = ["decision_date", "instrument_id"]
    if panel.duplicated(key_columns).any():
        raise ValueError("C4 target panel must have one row per decision date and instrument")
    return panel.set_index(key_columns, drop=False)


def _attach_realized_targets(
    rows: list[dict], panel: pd.DataFrame, target_lookup: pd.DataFrame | None = None
) -> list[dict]:
    lookup = target_lookup if target_lookup is not None else _build_target_lookup(panel)
    enriched: list[dict] = []
    for source in rows:
        row = dict(source)
        key = (pd.Timestamp(row["decision_date"]), row["instrument_id"])
        try:
            target = lookup.loc[key]
        except KeyError:
            target = None
        horizon = int(row["horizon"])
        if target is None:
            row["target_return"] = np.nan
            row["target_status"] = "NO_TARGET_PANEL_ROW"
            row["target_end_close_date"] = pd.NaT
        else:
            row["target_return"] = target.get(f"target_return_h{horizon}", np.nan)
            row["target_status"] = target.get(f"target_status_h{horizon}", "NO_TARGET")
            row["target_end_close_date"] = target.get(f"target_end_close_date_h{horizon}", pd.NaT)
            if row["target_status"] not in ACCEPTED_TARGET_STATUSES:
                row["target_return"] = np.nan
        enriched.append(row)
    return enriched


def _selector_safe_snapshot_rows(rows: list[dict]) -> list[dict]:
    """Remove realized forward labels before assembling the Selector-facing C4 contract."""
    return [
        {key: value for key, value in row.items() if not key.startswith("target_")}
        for row in rows
    ]


def build_oos_forecasts(
    processed_db: Path = DEFAULT_DB,
    decision_panel_db: Path = DEFAULT_DECISION_DB,
) -> tuple[pd.DataFrame, list[dict], dict[str, Any]]:
    """Run all monthly expanding folds under the frozen five-model C4.4 contract."""
    if DEFAULT_PATHS != FIXED_PATHS or DEFAULT_BATCHES != FIXED_BATCHES or DEFAULT_SEED != FIXED_SEED:
        raise RuntimeError("C4.4 GARCH Monte Carlo constants differ from the frozen protocol")
    if MAX_WORKERS != FIXED_WORKERS:
        raise RuntimeError("C4.4 worker cap differs from the frozen five-process architecture")

    data_gate = build_c4_data_gate(processed_db, decision_panel_db)
    if data_gate.get("gate_status") != "PASS":
        raise RuntimeError(
            "C4.4 OOS execution blocked: current C4.0 Data Gate is not PASS"
        )
    _, series, decision_dates = load_c4_inputs(processed_db, decision_panel_db)
    target_panel = build_c4_target_panel(series, decision_dates)
    scaled_panel = add_causal_ewma_scales(target_panel, series, decision_dates)
    panel = build_c4_feature_panel(scaled_panel, series)
    target_lookup = _build_target_lookup(panel)
    decision_frame = pd.DataFrame({"decision_date": pd.to_datetime(decision_dates)})
    decision_frame["month"] = decision_frame["decision_date"].dt.to_period("M")
    fold_starts = (
        decision_frame.groupby("month", sort=True)["decision_date"]
        .min()
        .sort_values()
        .tolist()
    )

    all_rows: list[dict] = []
    fold_metadata: list[dict] = []
    module_snapshots: list[dict] = []
    executor = ProcessPoolExecutor(
        max_workers=FIXED_WORKERS,
        initializer=initialize_c4_worker,
        initargs=(panel, series),
    )
    try:
        for fold_start in fold_starts:
            fold_start = pd.Timestamp(fold_start)
            shared = prepare_shared_fold_parameters(series, fold_start)
            rows, execution = run_c4_fold_workers(
                panel,
                series,
                fold_start,
                shared,
                max_workers=FIXED_WORKERS,
                n_paths=FIXED_PATHS,
                n_batches=FIXED_BATCHES,
                seed=FIXED_SEED,
                executor=executor,
            )
            enriched = _attach_realized_targets(rows, panel, target_lookup)
            all_rows.extend(enriched)
            print(
                f"C4.4 fold {fold_start.date()} complete: "
                f"{execution['instrument_tasks_completed']}/{execution['instrument_tasks_submitted']} tasks; "
                f"peak workers={execution['observed_max_concurrency']}"
            )
            fold_metadata.append({
                "fold_start": fold_start,
                "shared_gaussian_garch_status": shared["gaussian_garch"].get("status"),
                "shared_student_t_garch_status": shared["student_t_garch"].get("status"),
                "shared_initial_variance": shared.get("initial_variance"),
                "parent_shared_fit_timings_seconds": shared.get("fit_timings_seconds", {}),
                "execution": execution,
            })
            execution_for_snapshots = _json_safe(execution)
            rows_by_date: dict[pd.Timestamp, list[dict]] = {}
            for row in enriched:
                rows_by_date.setdefault(pd.Timestamp(row["decision_date"]), []).append(row)
            for decision_date in sorted(rows_by_date):
                module_snapshots.append(
                    assemble_c4_module(
                        decision_date,
                        _selector_safe_snapshot_rows(rows_by_date[decision_date]),
                        execution_for_snapshots,
                        execution_metadata_is_json_safe=True,
                    )
                )

    finally:
        executor.shutdown(wait=True)
    forecasts = pd.DataFrame.from_records(all_rows)
    if forecasts.empty:
        raise RuntimeError("C4.4 runner produced no forecast rows")
    forecasts["decision_date"] = pd.to_datetime(forecasts["decision_date"])
    forecasts["target_end_close_date"] = pd.to_datetime(forecasts["target_end_close_date"])
    transform_errors = pd.to_numeric(
        forecasts.get("innovation_transform_max_abs_error", pd.Series(dtype=float)),
        errors="coerce",
    ).dropna()
    run_metadata = {
        "protocol": "stage3_c4_4_frozen_oos_protocol_v3.md",
        "simulation_method": "RANDOMIZED_SCRAMBLED_SOBOL",
        "garch_recursion_backend": GARCH_KERNEL_BACKEND,
        "student_t_inverse_cdf_backend": STUDENT_T_PPF_BACKEND,
        "total_parent_shared_fit_seconds": float(sum(
            item.get("parent_shared_fit_timings_seconds", {}).get("total", 0.0) for item in fold_metadata
        )),
        "universe": list(ASSET_IDS),
        "horizons": list(HORIZONS),
        "models": list(MODEL_IDS),
        "fold_count": int(len(fold_starts)),
        "forecast_rows": int(len(forecasts)),
        "first_fold": pd.Timestamp(fold_starts[0]).isoformat() if fold_starts else None,
        "last_fold": pd.Timestamp(fold_starts[-1]).isoformat() if fold_starts else None,
        "paths_per_origin": FIXED_PATHS,
        "batches": FIXED_BATCHES,
        "paths_per_batch": FIXED_PATHS // FIXED_BATCHES,
        "seed": FIXED_SEED,
        "max_workers": FIXED_WORKERS,
        "inner_threads_per_worker": 1,
        "oos_execution": True,
        "current_data_gate_status": data_gate.get("gate_status"),
        "observed_peak_worker_concurrency": int(max(
            (item["execution"].get("observed_max_concurrency", 0) for item in fold_metadata),
            default=0,
        )),
        "total_instrument_tasks_submitted": int(sum(
            item["execution"].get("instrument_tasks_submitted", 0) for item in fold_metadata
        )),
        "total_instrument_tasks_completed": int(sum(
            item["execution"].get("instrument_tasks_completed", 0) for item in fold_metadata
        )),
    }
    return forecasts, fold_metadata, {
        "run_metadata": run_metadata,
        "module_snapshots": module_snapshots,
        "data_gate": data_gate,
    }


def build_diagnostic_frames(forecasts: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Summarize POT fit provenance and fixed-path GARCH Monte Carlo diagnostics."""
    pot = forecasts.loc[forecasts["model"].eq("POT_GPD")].copy()
    pot_rows: list[dict] = []
    for (iid, horizon), group in pot.groupby(["instrument_id", "horizon"], sort=False):
        valid = group.loc[group["status"].eq("OK")]
        row = {
            "instrument_id": iid,
            "horizon": int(horizon),
            "n_forecast_origins": int(len(group)),
            "n_valid_pot_forecasts": int(len(valid)),
            "n_fit_status_ok": int(group["status"].eq("OK").sum()),
        }
        for column in ("n_train", "n_exceedances", "threshold_u", "p_u", "xi", "beta"):
            values = pd.to_numeric(valid[column], errors="coerce").dropna() if column in valid else pd.Series(dtype=float)
            row[f"median_{column}"] = float(values.median()) if len(values) else np.nan
        row["infinite_es_count"] = int(valid.get("es_status", pd.Series(dtype=object)).eq("INFINITE_ES").sum())
        row["other_es_unavailable_count"] = int(valid.get("es_status", pd.Series(dtype=object)).isin(["ES_NUMERICALLY_INVALID", "UNAVAILABLE"]).sum())
        pot_rows.append(row)

    garch = forecasts.loc[
        forecasts["model"].isin(["GAUSSIAN_GARCH_1_1", "STUDENT_T_GARCH_1_1"])
    ].copy()
    mc_rows: list[dict] = []
    for (iid, horizon, model), group in garch.groupby(
        ["instrument_id", "horizon", "model"], sort=False
    ):
        if "mc_paths" in group:
            attempted = group.loc[pd.to_numeric(group["mc_paths"], errors="coerce").notna()].copy()
        else:
            attempted = group.iloc[0:0].copy()
        for column in ("mc_se_var", "mc_se_es", "mc_reference_ewma_scale", "mc_precision_pass"):
            if column not in attempted:
                attempted[column] = pd.Series(dtype=float if column != "mc_precision_pass" else bool)
        attempted["relative_mc_se_var"] = (
            pd.to_numeric(attempted["mc_se_var"], errors="coerce")
            / pd.to_numeric(attempted["mc_reference_ewma_scale"], errors="coerce")
        )
        attempted["relative_mc_se_es"] = (
            pd.to_numeric(attempted["mc_se_es"], errors="coerce")
            / pd.to_numeric(attempted["mc_reference_ewma_scale"], errors="coerce")
        )
        mc_rows.append({
            "instrument_id": iid,
            "horizon": int(horizon),
            "model": model,
            "n_forecast_origins": int(len(group)),
            "n_mc_attempted": int(len(attempted)),
            "n_precision_pass": int(attempted.get("mc_precision_pass", pd.Series(dtype=bool)).fillna(False).sum()),
            "n_precision_fail": int((~attempted.get("mc_precision_pass", pd.Series(False, index=attempted.index)).fillna(False)).sum()),
            "median_relative_mc_se_var": float(attempted["relative_mc_se_var"].median()) if len(attempted) else np.nan,
            "median_relative_mc_se_es": float(attempted["relative_mc_se_es"].median()) if len(attempted) else np.nan,
        })
    return pd.DataFrame(pot_rows), pd.DataFrame(mc_rows)


def render_report(
    result: dict[str, Any],
    run_metadata: dict[str, Any],
    forecasts: pd.DataFrame,
    pot_diagnostics: pd.DataFrame,
    mc_diagnostics: pd.DataFrame,
) -> str:
    comparisons = result["comparisons"]
    calibration = result["calibration"]
    verdicts = result["verdicts"]
    model_metrics = result["model_metrics"]
    counts = verdicts["verdict"].value_counts().to_dict()
    lines = [
        "# Stage 3 / C4.4 — OOS Marginal Tail Risk Evaluation",
        "",
        "**Execution status:** COMPLETED",
        "",
        "This report is generated only by the explicit OOS execution command. It does not authorize Selector promotion.",
        "",
        "## Frozen execution contract",
        "",
        f"- Forecast rows: {run_metadata['forecast_rows']}",
        f"- Monthly expanding folds: {run_metadata['fold_count']}",
        f"- GARCH randomized QMC: {run_metadata['paths_per_origin']:,} paths/origin; {run_metadata['batches']} independent scrambled Sobol replicates × {run_metadata['paths_per_batch']:,}; seed {run_metadata['seed']}",
        f"- Maximum worker processes: {run_metadata['max_workers']}; observed peak: {run_metadata['observed_peak_worker_concurrency']}; one numerical-library thread per process",
        f"- Data Gate: {run_metadata['current_data_gate_status']}; instrument tasks completed/submitted: {run_metadata['total_instrument_tasks_completed']}/{run_metadata['total_instrument_tasks_submitted']}",
        f"- Comparison family: {len(comparisons)} fixed paired comparisons",
        f"- Calibration family: {len(calibration)} fixed VaR underestimation checks",
        f"- Paired bootstrap: {run_metadata['evaluation_protocol']['bootstrap_block_days']} calendar days; {run_metadata['evaluation_protocol']['bootstrap_repetitions']:,} reps; seed {run_metadata['evaluation_protocol']['bootstrap_seed']}; Holm FWER {run_metadata['evaluation_protocol']['holm_fwer']:.0%}",
        f"- Survival gates: relative pinball improvement >= {run_metadata['evaluation_protocol']['minimum_relative_improvement']:.0%}; coverage >= {run_metadata['evaluation_protocol']['minimum_coverage']:.0%}; >= {run_metadata['evaluation_protocol']['minimum_oos_breaches']} matched breaches; >= {run_metadata['evaluation_protocol']['minimum_nonoverlapping_blocks']} non-overlapping 40d blocks; POT >= {run_metadata['evaluation_protocol']['minimum_pot_breach_clusters']} breach clusters",
        "- GARCH Monte Carlo precision gates: VaR SE <=1% and ES SE <=2% of causal EWMA H-scale; no adaptive path increase or rerun",
        "",
        "## Challenger verdict counts",
        "",
        f"- SURVIVED: {counts.get('SURVIVED', 0)}",
        f"- KILLED: {counts.get('KILLED', 0)}",
        f"- INSUFFICIENT: {counts.get('INSUFFICIENT', 0)}",
        "",
        "## Per instrument × horizon × challenger",
        "",
        "| Instrument | H | Challenger | Verdict | Both baselines | Coverage/support | Calibration Holm p | Underestimation |",
        "|---|---:|---|---|---|---|---:|---|",
    ]
    for row in verdicts.itertuples(index=False):
        lines.append(
            f"| {row.instrument_id} | H{row.horizon} | {row.model} | {row.verdict} | "
            f"{'PASS' if row.both_baselines_passed else 'FAIL'} | "
            f"{'PASS' if row.support_ok else 'INSUFFICIENT'} | "
            f"{row.calibration_holm_p:.5g} | {'YES' if row.underestimation_confirmed else 'NO'} |"
        )
    lines += [
        "",
        "## All five model-level OOS metrics",
        "",
        "| Instrument | H | Model | Status | Coverage | Mean pinball | Mean FZ0 | Breaches | Clusters |",
        "|---|---:|---|---|---:|---:|---:|---:|---:|",
    ]
    for row in model_metrics.itertuples(index=False):
        pinball = "—" if not np.isfinite(row.mean_pinball) else f"{row.mean_pinball:.7g}"
        fz0 = "—" if not np.isfinite(row.mean_fz0) else f"{row.mean_fz0:.7g}"
        lines.append(
            f"| {row.instrument_id} | H{row.horizon} | {row.model} | {row.status} | {row.coverage:.1%} | "
            f"{pinball} | {fz0} | {row.n_breaches} | {row.breach_clusters} |"
        )
    lines += [
        "",
        "## POT-GPD fit diagnostics",
        "",
        "| Instrument | H | Valid forecasts | Median train N | Median exceedances | Median u | Median p_u | Median xi | Median beta | Infinite ES |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in pot_diagnostics.itertuples(index=False):
        def fmt(value):
            return "—" if not np.isfinite(value) else f"{value:.5g}"
        lines.append(
            f"| {row.instrument_id} | H{row.horizon} | {row.n_valid_pot_forecasts} | "
            f"{fmt(row.median_n_train)} | {fmt(row.median_n_exceedances)} | {fmt(row.median_threshold_u)} | "
            f"{fmt(row.median_p_u)} | {fmt(row.median_xi)} | {fmt(row.median_beta)} | {row.infinite_es_count} |"
        )
    lines += [
        "",
        "## GARCH Monte Carlo precision diagnostics",
        "",
        "| Instrument | H | Model | MC attempted | Precision pass | Precision fail | Median VaR SE / EWMA scale | Median ES SE / EWMA scale |",
        "|---|---:|---|---:|---:|---:|---:|---:|",
    ]
    for row in mc_diagnostics.itertuples(index=False):
        var_se = "—" if not np.isfinite(row.median_relative_mc_se_var) else f"{row.median_relative_mc_se_var:.3%}"
        es_se = "—" if not np.isfinite(row.median_relative_mc_se_es) else f"{row.median_relative_mc_se_es:.3%}"
        lines.append(
            f"| {row.instrument_id} | H{row.horizon} | {row.model} | {row.n_mc_attempted} | "
            f"{row.n_precision_pass} | {row.n_precision_fail} | {var_se} | {es_se} |"
        )
    lines += [
        "",
        "## Paired VaR pinball comparisons",
        "",
        "| Instrument | H | Challenger | Baseline | Relative improvement | Bootstrap CI | Holm p | Paired N | Paired coverage | Breaches C/B | Support |",
        "|---|---:|---|---|---:|---|---:|---:|---:|---:|---|",
    ]
    for row in comparisons.itertuples(index=False):
        rel = "—" if not np.isfinite(row.relative_improvement) else f"{row.relative_improvement:.2%}"
        ci = "—" if not np.isfinite(row.bootstrap_ci_lower) else f"[{row.bootstrap_ci_lower:.6g}, {row.bootstrap_ci_upper:.6g}]"
        lines.append(
            f"| {row.instrument_id} | H{row.horizon} | {row.challenger} | {row.baseline} | "
            f"{rel} | {ci} | {row.p_holm:.5g} | {row.n_paired} | "
            f"{row.paired_coverage:.1%} | {row.paired_challenger_breaches}/{row.paired_baseline_breaches} | "
            f"{'PASS' if row.support_ok else 'INSUFFICIENT'} |"
        )
    lines += [
        "",
        "## Calibration and tail support",
        "",
        "| Instrument | H | Challenger | Status | Coverage | Breaches | Breach rate | 95% CI | Clusters | 40d blocks | Calibration Holm p |",
        "|---|---:|---|---|---:|---:|---:|---|---:|---:|---:|",
    ]
    model_index = model_metrics.set_index(["instrument_id", "horizon", "model"])
    for row in calibration.itertuples(index=False):
        metric = model_index.loc[(row.instrument_id, row.horizon, row.model)]
        lines.append(
            f"| {row.instrument_id} | H{row.horizon} | {row.model} | {row.status} | {metric['coverage']:.1%} | "
            f"{row.n_breaches} | {'—' if not np.isfinite(row.breach_rate) else f'{row.breach_rate:.2%}'} | "
            f"{'—' if not np.isfinite(row.ci_lower) else f'[{row.ci_lower:.2%}, {row.ci_upper:.2%}]'} | "
            f"{metric['breach_clusters']} | {metric['nonoverlapping_40d_blocks']} | {row.p_holm:.5g} |"
        )
    lines += [
        "",
        "## Interpretation boundary",
        "",
        "- Pinball loss is the primary VaR score; FZ0 is secondary and only computed where both models provide valid finite ES.",
        "- A SURVIVED result is local to one challenger × instrument × horizon and means the frozen OOS forecast criteria were met against both baselines.",
        "- KILLED means the registered data/support gates were met but one or more survival criteria failed.",
        "- INSUFFICIENT means the frozen coverage, temporal-support, tail-support, calibration or inference requirements prevented a verdict.",
        "- No averaging across assets is used to conceal local failures.",
        "- These results do not establish PnL, tradability, portfolio utility, Selector admission or production Risk Manager suitability.",
        "",
    ]
    return "\n".join(lines)


def execute_oos(
    processed_db: Path = DEFAULT_DB,
    decision_panel_db: Path = DEFAULT_DECISION_DB,
    output_dir: Path = OUTPUT_DIR,
    report_path: Path = DEFAULT_REPORT,
) -> dict[str, Any]:
    readiness = run_readiness_checks()
    if readiness.get("status") != "PASS":
        raise RuntimeError("C4.4 OOS execution blocked: deterministic readiness checks are not PASS")
    forecasts, fold_metadata, auxiliary = build_oos_forecasts(processed_db, decision_panel_db)
    evaluation = evaluate_c4_oos(forecasts)
    auxiliary["run_metadata"]["evaluation_protocol"] = evaluation["protocol"]
    pot_diagnostics, mc_diagnostics = build_diagnostic_frames(forecasts)
    output_dir.mkdir(parents=True, exist_ok=True)
    forecasts.to_csv(output_dir / "oos_forecasts.csv", index=False)
    evaluation["model_metrics"].to_csv(output_dir / "model_metrics.csv", index=False)
    evaluation["comparisons"].to_csv(output_dir / "paired_comparisons.csv", index=False)
    evaluation["calibration"].to_csv(output_dir / "var_calibration.csv", index=False)
    evaluation["verdicts"].to_csv(output_dir / "model_verdicts.csv", index=False)
    pot_diagnostics.to_csv(output_dir / "pot_diagnostics.csv", index=False)
    mc_diagnostics.to_csv(output_dir / "garch_mc_diagnostics.csv", index=False)
    with (output_dir / "fold_metadata.json").open("w", encoding="utf-8") as handle:
        json.dump(_json_safe(fold_metadata), handle, ensure_ascii=False, indent=2)
    with (output_dir / "module_snapshots.jsonl").open("w", encoding="utf-8") as handle:
        for module in auxiliary["module_snapshots"]:
            handle.write(json.dumps(_json_safe(module), ensure_ascii=False) + "\n")
    with (output_dir / "run_metadata.json").open("w", encoding="utf-8") as handle:
        json.dump(_json_safe(auxiliary["run_metadata"]), handle, ensure_ascii=False, indent=2)
    with (output_dir / "data_gate.json").open("w", encoding="utf-8") as handle:
        json.dump(_json_safe(auxiliary["data_gate"]), handle, ensure_ascii=False, indent=2)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        render_report(evaluation, auxiliary["run_metadata"], forecasts, pot_diagnostics, mc_diagnostics),
        encoding="utf-8",
    )
    return {
        "status": "COMPLETED",
        "output_dir": str(output_dir),
        "report": str(report_path),
        "run_metadata": auxiliary["run_metadata"],
        "verdict_counts": evaluation["verdicts"]["verdict"].value_counts().to_dict(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="C4.4 readiness checks and frozen OOS experiment")
    parser.add_argument(
        "--execute-oos",
        action="store_true",
        help="Explicitly execute the full C4.4 OOS walk-forward experiment (40,960 randomized Sobol paths/origin).",
    )
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-panel-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()

    readiness = run_readiness_checks()
    print(f"C4.4 readiness: {readiness['status']}")
    for name, passed in readiness["checks"].items():
        print(f"- {name}: {'PASS' if passed else 'FAIL'}")
    if readiness["status"] != "PASS":
        raise SystemExit(2)
    if not args.execute_oos:
        print("No OOS data loaded and no forecast run. Use --execute-oos only after readiness review.")
        return
    result = execute_oos(
        args.processed_db,
        args.decision_panel_db,
        args.output_dir,
        args.report,
    )
    print(f"C4.4 OOS: {result['status']}")
    print(f"Report: {result['report']}")
    print(f"Outputs: {result['output_dir']}")


if __name__ == "__main__":
    main()
