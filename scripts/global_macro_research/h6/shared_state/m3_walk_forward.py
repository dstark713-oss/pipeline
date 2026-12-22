from __future__ import annotations

import hashlib
import json
import os
import pickle
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import sklearn

from .coordinates import build_raw_coordinate_panel
from .data import DEFAULT_DB, DEFAULT_DECISION_DB, ROOT, TARGET_IDS, load_inputs
from .h6_common import (
    build_future_targets,
    monthly_expanding_folds,
    select_profile_training_observations,
    source_anchor_timestamps,
)
from .hmm_inputs import fit_hmm_a, transform_hmm_a_raw
from .m3_inference import FACTOR_PREFIX, build_m3_confirmatory_tests
from .m3_quantile import fit_ridge_quantile

HORIZONS = (5, 20)
QUANTILES = (0.25, 0.50, 0.75)
RIDGE_ALPHA = 1.0
DEFAULT_OUTPUT = ROOT / "data" / "gm_dataset" / "h6_shared_state" / "m3"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_m3_report.md"
PERIODS = ("pre_2020", "2020_2021", "2022_2023", "2024_onward")
MAX_POSITIVE_CONTRIBUTION_SHARE = 0.60
MAX_2024_RELATIVE_MSE_DEGRADATION = 0.05
M3_PCA_COMPONENTS = 8


def _fingerprint(frame):
    return hashlib.sha256(
        pd.util.hash_pandas_object(frame, index=True).to_numpy().tobytes()
    ).hexdigest()


def _implementation_fingerprint():
    module_dir = Path(__file__).resolve().parent
    digest = hashlib.sha256()
    for path in sorted(module_dir.glob("*.py")):
        digest.update(path.name.encode("utf-8"))
        digest.update(path.read_bytes())
    return digest.hexdigest()


def _atomic_pickle_dump(value, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("wb") as handle:
        pickle.dump(value, handle, protocol=pickle.HIGHEST_PROTOCOL)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


def _write_frame(frame, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    csv_path, parquet_path = path.with_suffix(".csv"), path.with_suffix(".parquet")
    if path.suffix.lower() == ".csv":
        parquet_path.unlink(missing_ok=True)
        frame.to_csv(csv_path, index=False)
        return csv_path
    try:
        frame.to_parquet(parquet_path, index=False)
        csv_path.unlink(missing_ok=True)
        return parquet_path
    except (ImportError, ValueError, OSError):
        parquet_path.unlink(missing_ok=True)
        frame.to_csv(csv_path, index=False)
        return csv_path


def _validate_checkpoint_prefix(checkpoint_dir, fold_count):
    missing = False
    for number in range(1, fold_count + 1):
        exists = (checkpoint_dir / f"fold_{number:04d}.pkl").exists()
        if not exists:
            missing = True
        elif missing:
            raise ValueError(
                "Non-contiguous M3 checkpoint history. Refusing to resume across a missing fold."
            )



def _align_factor_basis(previous_components, current_components):
    """Orthogonally align adjacent fold PCA bases in the common M0 feature space."""
    current = np.asarray(current_components, dtype=float)
    if current.ndim != 2 or not np.isfinite(current).all():
        raise ValueError("Current M3 PCA components must be a finite matrix")
    if previous_components is None:
        return np.eye(current.shape[0]), current.copy(), {
            "mean_loading_cosine": 1.0,
            "minimum_principal_cosine": 1.0,
        }
    previous = np.asarray(previous_components, dtype=float)
    if previous.shape != current.shape or not np.isfinite(previous).all():
        raise ValueError(
            "Adjacent M3 folds selected incompatible PCA factor dimensions; "
            "refusing to pad, truncate or pool incomparable factor coordinates."
        )
    cross = previous @ current.T
    left, singular_values, right = np.linalg.svd(cross, full_matrices=False)
    rotation = left @ right
    aligned = rotation @ current
    cosines = np.clip(singular_values, 0.0, 1.0)
    return rotation, aligned, {
        "mean_loading_cosine": float(np.mean(np.sum(previous * aligned, axis=1))),
        "minimum_principal_cosine": float(np.min(cosines)),
    }

def _period_label(value):
    date = pd.Timestamp(value)
    if date < pd.Timestamp("2020-01-01"):
        return "pre_2020"
    if date < pd.Timestamp("2022-01-01"):
        return "2020_2021"
    if date < pd.Timestamp("2024-01-01"):
        return "2022_2023"
    return "2024_onward"


def _attach_frame(raw, targets, anchors, indices, fold, decision_dates, date_to_index):
    frame = raw.iloc[indices].reset_index(drop=True).copy()
    for column in targets.columns:
        if column != "decision_date":
            frame[column] = targets.iloc[indices][column].to_numpy()
    dates = pd.Series(decision_dates[indices].astype(str))
    for iid in TARGET_IDS:
        frame[f"{iid}__source_anchor"] = np.asarray(anchors[iid], dtype=object)[indices]
    frame["fold_id"] = fold.fold_id
    frame["first_oos_date"] = fold.test_start
    frame["decision_index"] = dates.map(date_to_index).to_numpy(dtype=np.int64)
    frame["period"] = dates.map(_period_label).to_numpy()
    return frame


def _fit_quantile_profiles(train_frame, factor_names, first_oos_date):
    fits, rows = {}, []
    for iid in TARGET_IDS:
        for horizon in HORIZONS:
            target = f"{iid}__H{horizon}"
            selected = select_profile_training_observations(
                train_frame, iid, horizon, first_oos_date
            )
            y = pd.to_numeric(selected[target], errors="coerce").to_numpy(dtype=float)
            x = selected[factor_names].to_numpy(dtype=float)
            valid = np.isfinite(y) & np.isfinite(x).all(axis=1)
            y, x = y[valid], x[valid]
            baseline = float(np.mean(y)) if len(y) else np.nan
            selected_valid = selected.loc[valid].copy()
            period_labels = selected_valid["decision_date"].map(_period_label) if len(selected_valid) else pd.Series(dtype=object)
            period_support = {
                period: int((period_labels == period).sum()) for period in PERIODS
            }
            fit = {
                "status": "INSUFFICIENT_PURGED_TARGETS",
                "baseline": baseline,
                "n_train": int(len(y)),
                "models": {},
                "train_target_max_end": (
                    str(pd.to_datetime(selected_valid[f"{target}__end_date"]).max().date())
                    if len(selected_valid) and selected_valid[f"{target}__end_date"].notna().any()
                    else None
                ),
                "feature_names": factor_names,
                "train_min": None,
                "train_max": None,
                "train_period_support": period_support,
            }
            if len(y) > len(factor_names) + 1 and np.linalg.matrix_rank(
                np.column_stack([np.ones(len(x)), x])
            ) == len(factor_names) + 1:
                fit["train_min"] = np.min(x, axis=0)
                fit["train_max"] = np.max(x, axis=0)
                try:
                    for quantile in QUANTILES:
                        model = fit_ridge_quantile(
                            x, y, quantile=quantile, alpha=RIDGE_ALPHA
                        )
                        if not model.converged:
                            raise RuntimeError(
                                f"L-BFGS did not converge for q={quantile} after {model.n_iter} iterations"
                            )
                        fit["models"][quantile] = {
                            "intercept": model.intercept,
                            "coef": np.asarray(model.coef, dtype=float),
                            "iterations": model.n_iter,
                            "objective": model.objective,
                        }
                    fit["status"] = "FITTED"
                except (ValueError, FloatingPointError, RuntimeError) as error:
                    fit["status"] = f"QUANTILE_FIT_FAILED:{type(error).__name__}"
                    fit["models"] = {}
            fits[(iid, horizon)] = fit
            row = {
                "instrument_id": iid,
                "horizon": horizon,
                "status": fit["status"],
                "n_train": fit["n_train"],
                "baseline_mean": baseline,
                "train_target_max_end": fit["train_target_max_end"],
                "alpha": RIDGE_ALPHA,
                "quantiles": list(QUANTILES),
                "train_period_support": period_support,
            }
            for quantile, model in fit["models"].items():
                label = f"q{int(quantile * 100)}"
                row[f"{label}_intercept"] = model["intercept"]
                row[f"{label}_coefficients"] = model["coef"].tolist()
            rows.append(row)
    return fits, rows


def _predict_profiles(oos_frame, fits, factor_names):
    rows = []
    x_all = oos_frame[factor_names].to_numpy(dtype=float)
    valid_x = np.isfinite(x_all).all(axis=1)
    for (iid, horizon), fit in fits.items():
        target = f"{iid}__H{horizon}"
        if target in oos_frame.columns:
            actual = pd.to_numeric(oos_frame[target], errors="coerce").to_numpy(dtype=float)
        else:
            # Prediction/domain diagnostics do not require a realized target.
            actual = np.full(len(oos_frame), np.nan, dtype=float)
        part = oos_frame[
            ["fold_id", "decision_date", "decision_index", "period"]
        ].copy()
        part["instrument_id"] = iid
        part["horizon"] = horizon
        part["actual"] = actual
        part["baseline_mean"] = fit["baseline"]
        part["n_train"] = fit["n_train"]
        for period in PERIODS:
            part[f"train_support_{period}"] = int(fit["train_period_support"].get(period, 0))
        q_predictions = {
            q: np.full(len(oos_frame), np.nan, dtype=float) for q in QUANTILES
        }
        out_domain = np.ones(len(oos_frame), dtype=bool)
        domain_distance = np.full(len(oos_frame), np.nan, dtype=float)
        if fit["status"] == "FITTED":
            for q, model in fit["models"].items():
                q_predictions[q][valid_x] = (
                    model["intercept"] + x_all[valid_x] @ model["coef"]
                )
            lower = np.asarray(fit["train_min"], dtype=float)
            upper = np.asarray(fit["train_max"], dtype=float)
            violations = np.maximum(np.maximum(lower - x_all, x_all - upper), 0.0)
            domain_distance[valid_x] = np.max(violations[valid_x], axis=1)
            out_domain[valid_x] = (violations[valid_x] > 0.0).any(axis=1)
        statuses = np.full(len(oos_frame), "INCOMPLETE_STATE_VECTOR", dtype=object)
        if fit["status"] != "FITTED":
            statuses[valid_x] = "MODEL_FIT_FAILED"
        else:
            statuses[valid_x & ~out_domain] = "OK"
            statuses[valid_x & out_domain] = "OUT_OF_DOMAIN"
        part["status"] = statuses
        part["out_of_domain"] = out_domain
        part["domain_distance"] = domain_distance
        for q in QUANTILES:
            part[f"q{int(q * 100)}"] = q_predictions[q]
        rows.append(part)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def _build_stability(
    profiles, fit_frame, minimum_period_support_observations,
    minimum_factor_subspace_cosine,
):
    rows = []
    for iid in TARGET_IDS:
        for horizon in HORIZONS:
            part = profiles[(profiles.instrument_id == iid) & (profiles.horizon == horizon)].copy()
            valid = part[
                part.actual.notna() & part.baseline_mean.notna()
                & part.q50.notna() & part.status.eq("OK")
            ]
            period_effects = (
                valid.assign(excess=valid.actual - valid.baseline_mean)
                .groupby("period").excess.mean()
            )
            positive = int((period_effects > 0).sum())
            negative = int((period_effects < 0).sum())
            direction_pass = max(positive, negative) >= 2
            positive_contrib = period_effects.clip(lower=0.0)
            total_positive = float(positive_contrib.sum())
            max_share = (
                float(positive_contrib.max() / total_positive)
                if total_positive > 0 else 0.0
            )
            concentration_pass = max_share <= MAX_POSITIVE_CONTRIBUTION_SHARE
            recent = valid[valid.period == "2024_onward"]
            recent_model_mse = float(np.mean((recent.actual - recent.q50) ** 2)) if len(recent) else np.nan
            recent_base_mse = float(np.mean((recent.actual - recent.baseline_mean) ** 2)) if len(recent) else np.nan
            degradation = (
                recent_model_mse / recent_base_mse - 1.0
                if np.isfinite(recent_model_mse) and np.isfinite(recent_base_mse)
                and recent_base_mse > 0 else np.nan
            )
            degradation_pass = bool(np.isfinite(degradation) and degradation <= MAX_2024_RELATIVE_MSE_DEGRADATION)
            fit_part = fit_frame[
                (fit_frame.instrument_id == iid) & (fit_frame.horizon == horizon)
            ].sort_values("fold_id")
            latest_support = (
                fit_part.iloc[-1]["train_period_support"]
                if len(fit_part) else {}
            )
            supported_periods = sum(
                int(latest_support.get(period, 0)) >= minimum_period_support_observations
                for period in PERIODS
            )
            support_gate_pass = bool(supported_periods >= 3)
            support_two_periods_pass = bool(supported_periods >= 2)
            minimum_observed_factor_cosine = (
                float(fit_frame.factor_subspace_minimum_principal_cosine.min())
                if len(fit_frame) else np.nan
            )
            factor_stability_pass = bool(
                np.isfinite(minimum_observed_factor_cosine)
                and minimum_observed_factor_cosine >= minimum_factor_subspace_cosine
            )
            coverage = float(len(valid) / len(part)) if len(part) else 0.0
            ood_share = float(part.out_of_domain.fillna(True).mean()) if len(part) else 1.0
            coverage_pass = bool(len(valid) > 0 and coverage > 0.0)
            rows.append({
                "model": "M3", "instrument_id": iid, "horizon": horizon,
                "oos_observations": int(len(valid)),
                "minimum_period_support_observations": int(minimum_period_support_observations),
                "supported_training_periods": int(supported_periods),
                "support_two_periods_pass": support_two_periods_pass,
                "support_gate_pass": support_gate_pass,
                "minimum_factor_subspace_cosine": minimum_observed_factor_cosine,
                "minimum_factor_subspace_cosine_required": float(minimum_factor_subspace_cosine),
                "factor_stability_pass": factor_stability_pass,
                "positive_direction_periods": positive,
                "negative_direction_periods": negative,
                "direction_consistency_pass": direction_pass,
                "max_positive_contribution_share": max_share,
                "positive_contribution_concentration_pass": concentration_pass,
                "2024_model_mse": recent_model_mse,
                "2024_baseline_mse": recent_base_mse,
                "2024_relative_mse_degradation": degradation,
                "2024_degradation_pass": degradation_pass,
                "profile_coverage_share": coverage,
                "oos_out_of_domain_share": ood_share,
                "coverage_pass": coverage_pass,
                "profile_stability_pass": bool(
                    support_gate_pass and factor_stability_pass and direction_pass
                    and concentration_pass and degradation_pass and coverage_pass
                ),
            })
    return pd.DataFrame(rows)


def _build_report(metadata, inference, stability, fit_frame):
    local = stability[stability.profile_stability_pass]
    local_pairs = len(local)
    instruments = local.instrument_id.nunique() if local_pairs else 0
    horizons = set(local.horizon.tolist()) if local_pairs else set()
    lines = [
        "# H6 M3 — Continuous Factor State report", "",
        "## Run", "",
        f"- Run UTC: {metadata.get('created_utc')}",
        f"- Code commit: {metadata.get('code_commit')}",
        f"- Decision rows: {metadata.get('decision_rows')}",
        f"- Monthly expanding folds: {metadata.get('fold_count')}",
        f"- PCA components: fixed at {metadata.get('pca_components_fixed')} for every valid M3 fold",
        f"- Observed valid-fold component range: {metadata.get('component_count_range')}",
        f"- Minimum adjacent-fold mean loading cosine: {metadata.get('minimum_factor_alignment_mean_cosine')}",
        f"- Observed minimum adjacent-fold principal cosine: {metadata.get('observed_minimum_factor_subspace_cosine')}",
        f"- L2 ridge quantile alpha: {RIDGE_ALPHA}",
        f"- Minimum complete training observations per period: {metadata.get('minimum_period_support_observations')}",
        f"- Minimum approved adjacent-fold factor subspace cosine: {metadata.get('minimum_factor_subspace_cosine')}",
        f"- Quantiles: {', '.join(str(q) for q in QUANTILES)}",
        f"- Confirmatory hypotheses: {len(inference)}/20",
        f"- Fit records: {len(fit_frame)}; fitted: {int(fit_frame.status.eq('FITTED').sum())}",
        "", "## Stability and local gates", "",
        f"- Profiles passing stability gates: {local_pairs}/20",
        f"- Distinct instruments: {instruments}/10",
        f"- Horizons represented: {', '.join('H'+str(x) for x in sorted(horizons)) or 'none'}",
        "- OOD is reported as a diagnostic; no post-hoc OOD-share cutoff is imposed.",
        "- Local statistical confirmation and M3 family verdict remain pending the fixed Holm(140) calculation.",
        "", "## Confirmatory inference", "",
        "| Instrument | Horizon | Status | N | HAC lag | Joint p-value |",
        "|---|---:|---|---:|---:|---:|",
    ]
    for row in inference.sort_values(["instrument_id", "horizon"]).to_dict("records"):
        p = row.get("p_value")
        p_text = f"{float(p):.6g}" if p is not None and np.isfinite(p) else "1"
        lines.append(
            f"| {row['instrument_id']} | H{row['horizon']} | {row['status']} | "
            f"{row.get('n_observations', 0)} | {row.get('hac_lag', row['horizon']-1)} | {p_text} |"
        )
    lines += ["", "## Stability detail", "",
        "| Instrument | Horizon | Stable | Support periods | OOS N | Coverage | 2024 degradation | OOD share |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for row in stability.sort_values(["instrument_id", "horizon"]).to_dict("records"):
        def fmt(value):
            return "—" if value is None or pd.isna(value) else f"{float(value):.4f}"
        lines.append(
            f"| {row['instrument_id']} | H{row['horizon']} | "
            f"{'PASS' if row['profile_stability_pass'] else 'FAIL'} | "
            f"{row['supported_training_periods']}/4 | {row['oos_observations']} | "
            f"{fmt(row['profile_coverage_share'])} | {fmt(row['2024_relative_mse_degradation'])} | "
            f"{fmt(row['oos_out_of_domain_share'])} |"
        )
    lines += ["", "## Interpretation boundary", "",
        "M3 is a continuous conditional-association challenger. It does not emit a directional forecast, "
        "trading signal, volatility forecast, VaR/ES, portfolio weight, or Selector input.",
        "The q25/q50/q75 surfaces are descriptive conditional profiles. The 20 joint tests concern "
        "the mean cumulative-return association with continuous factor scores and use HAC lag H-1.",
        "No final branch verdict is assigned before raw p-values from EDA (40), HMM-A (40), HMM-B (40), "
        "and M3 (20) are combined in the registered Holm family of 140.",
        ""]
    return "\n".join(lines)


def run_m3_walk_forward(
    inputs,
    *,
    output_dir: Path = DEFAULT_OUTPUT,
    report_path: Path = DEFAULT_REPORT,
    progress: bool = True,
    minimum_period_support_observations: int | None = None,
    minimum_factor_subspace_cosine: float | None = None,
):
    if minimum_period_support_observations is None:
        raise ValueError(
            "M3 period-support minimum is not frozen. First run "
            "python -m scripts.global_macro_research.h6.shared_state.diagnose_m3_support, "
            "review the non-model period counts, then pass the owner-approved positive "
            "minimum with --minimum-period-support before any real-data M3 walk-forward."
        )
    if int(minimum_period_support_observations) < 1:
        raise ValueError("M3 period-support minimum must be a positive integer")
    if minimum_factor_subspace_cosine is None:
        raise ValueError(
            "M3 factor-stability minimum is not frozen. Review h6_m3_preflight_report.md "
            "from diagnose_m3_support and pass an owner-approved value in [0, 1]."
        )
    if not 0.0 <= float(minimum_factor_subspace_cosine) <= 1.0:
        raise ValueError("M3 minimum factor subspace cosine must be in [0, 1]")
    minimum_period_support_observations = int(minimum_period_support_observations)
    minimum_factor_subspace_cosine = float(minimum_factor_subspace_cosine)
    started = time.monotonic()
    output_dir, report_path = Path(output_dir), Path(report_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    raw = build_raw_coordinate_panel(inputs)
    targets = build_future_targets(inputs)
    if not raw.decision_date.equals(targets.decision_date):
        raise RuntimeError("M3 raw coordinate and target decision grids differ")
    dates = inputs.decision_dates
    folds = monthly_expanding_folds(dates)
    anchors = source_anchor_timestamps(inputs, dates)
    date_to_index = {str(value): index for index, value in enumerate(dates.astype(str))}
    checkpoint_dir = output_dir / "checkpoints"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    _validate_checkpoint_prefix(checkpoint_dir, len(folds))
    manifest = {
        "schema_version": "h6_m3_fold_checkpoint_v2",
        "implementation_fingerprint": _implementation_fingerprint(),
        "input_fingerprints": {
            "m0_raw_coordinates": _fingerprint(raw),
            "targets": _fingerprint(targets),
        },
        "folds": [
            {"fold_id": f.fold_id, "train_cutoff": f.train_cutoff,
             "test_start": f.test_start, "test_end": f.test_end}
            for f in folds
        ],
        "model_config": {
            "alpha": RIDGE_ALPHA, "quantiles": list(QUANTILES),
            "horizons": list(HORIZONS),
            "minimum_period_support_observations": minimum_period_support_observations,
            "minimum_factor_subspace_cosine": minimum_factor_subspace_cosine,
            "pca_components_fixed": M3_PCA_COMPONENTS,
        },
        "libraries": {"python": sys.version.split()[0], "numpy": np.__version__,
                      "pandas": pd.__version__, "scipy": scipy.__version__,
                      "scikit_learn": sklearn.__version__},
    }
    manifest_path = checkpoint_dir / "manifest.json"
    if manifest_path.exists():
        existing = json.loads(manifest_path.read_text(encoding="utf-8"))
        if existing != manifest:
            raise ValueError("M3 checkpoint manifest mismatch. Use a new output directory; no artifacts were overwritten.")
    else:
        if any(checkpoint_dir.glob("fold_*.pkl")):
            raise ValueError("M3 checkpoints exist without a manifest. Refusing unsafe resume.")
        temporary = manifest_path.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        os.replace(temporary, manifest_path)

    oos_parts, profile_parts, fit_rows = [], [], []
    previous_components = None
    total = len(folds)
    for fold_number, fold in enumerate(folds, start=1):
        checkpoint = checkpoint_dir / f"fold_{fold_number:04d}.pkl"
        if checkpoint.exists():
            with checkpoint.open("rb") as handle:
                payload = pickle.load(handle)
            if payload.get("schema_version") != "h6_m3_fold_checkpoint_v2" or payload.get("fold_id") != fold.fold_id:
                raise ValueError(f"Invalid M3 checkpoint: {checkpoint}")
            if (
                "oos_frame" not in payload or len(payload["oos_frame"]) == 0
                or "aligned_components" not in payload
            ):
                raise ValueError(f"Incomplete M3 checkpoint {checkpoint}: oos_frame/aligned_components")
            saved_components = payload["aligned_components"]
            previous_components = (
                None if saved_components is None
                else np.asarray(saved_components, dtype=float)
            )
            expected_profiles = 20 * len(payload["oos_frame"])
            for key, expected in (("profile_rows", expected_profiles), ("fit_rows", 20)):
                if key not in payload or len(payload[key]) != expected:
                    raise ValueError(f"Incomplete M3 checkpoint {checkpoint}: {key}")
            oos_parts.append(payload["oos_frame"])
            profile_parts.append(payload["profile_rows"])
            fit_rows.extend(payload["fit_rows"])
            if progress:
                print(f"M3 fold {fold_number}/{total} ({fold.fold_id}) loaded from checkpoint")
            continue

        train_raw = raw.iloc[fold.train_indices].reset_index(drop=True)
        test_raw = raw.iloc[fold.test_indices].reset_index(drop=True)
        train_frame = _attach_frame(
            raw, targets, anchors, fold.train_indices, fold, dates, date_to_index
        )
        oos_frame = _attach_frame(
            raw, targets, anchors, fold.test_indices, fold, dates, date_to_index
        )
        try:
            transform, train_scores = fit_hmm_a(train_raw, fixed_components=M3_PCA_COMPONENTS)
            test_scores = transform_hmm_a_raw(test_raw, transform)
        except (ValueError, FloatingPointError, np.linalg.LinAlgError) as error:
            # Early expanding folds can legitimately lack two complete M0 rows.
            # Preserve their canonical OOS dates and checkpoint an explicit
            # unavailable profile rather than aborting the entire walk-forward.
            factor_names = []
            fits = {}
            fold_fit_rows = []
            for iid in TARGET_IDS:
                for horizon in HORIZONS:
                    support = {period: 0 for period in PERIODS}
                    fits[(iid, horizon)] = {
                        "status": "INVALID_TRANSFORM",
                        "baseline": np.nan,
                        "n_train": 0,
                        "models": {},
                        "train_period_support": support,
                        "train_min": None,
                        "train_max": None,
                    }
                    fold_fit_rows.append({
                        "instrument_id": iid,
                        "horizon": horizon,
                        "status": "INVALID_TRANSFORM",
                        "n_train": 0,
                        "baseline_mean": np.nan,
                        "train_target_max_end": None,
                        "alpha": RIDGE_ALPHA,
                        "quantiles": list(QUANTILES),
                        "train_period_support": support,
                        "transform_error": f"{type(error).__name__}: {error}",
                    })
            profile_frame = _predict_profiles(oos_frame, fits, factor_names)
            component_count = np.nan
            factor_mean = None
            factor_scale = None
            factor_alignment = {
                "mean_loading_cosine": np.nan,
                "minimum_principal_cosine": np.nan,
            }
        else:
            rotation, aligned_components, factor_alignment = _align_factor_basis(
                previous_components, transform.pca.components_
            )
            if previous_components is not None:
                train_scores = train_scores @ rotation.T
                test_scores = test_scores @ rotation.T
            previous_components = aligned_components.copy()
            factor_names = [f"{FACTOR_PREFIX}{i}" for i in range(train_scores.shape[1])]
            train_factor_valid = np.isfinite(train_scores).all(axis=1)
            if int(train_factor_valid.sum()) < 2:
                raise RuntimeError(
                    f"M3 fold {fold.fold_id} has fewer than two complete train factor rows"
                )
            factor_mean = np.mean(train_scores[train_factor_valid], axis=0)
            factor_scale = np.std(train_scores[train_factor_valid], axis=0, ddof=0)
            if not np.isfinite(factor_scale).all() or np.any(factor_scale <= 0.0):
                raise RuntimeError(f"M3 fold {fold.fold_id} has an invalid train-only factor scale")
            train_scores = (train_scores - factor_mean) / factor_scale
            test_factor_valid = np.isfinite(test_scores).all(axis=1)
            test_scores[test_factor_valid] = (
                test_scores[test_factor_valid] - factor_mean
            ) / factor_scale
            for index, name in enumerate(factor_names):
                train_frame[name] = train_scores[:, index]
                oos_frame[name] = test_scores[:, index]
            train_frame = train_frame[
                (train_frame.decision_date < fold.test_start)
            ].copy()
            fits, fold_fit_rows = _fit_quantile_profiles(
                train_frame, factor_names, fold.test_start
            )
            profile_frame = _predict_profiles(oos_frame, fits, factor_names)
            component_count = int(train_scores.shape[1])
        fold_fit_rows = [
            {
                "fold_id": fold.fold_id,
                "component_count": component_count,
                "factor_train_mean": factor_mean.tolist() if factor_mean is not None else None,
                "factor_train_scale": factor_scale.tolist() if factor_scale is not None else None,
                "factor_alignment_mean_loading_cosine": factor_alignment["mean_loading_cosine"],
                "factor_subspace_minimum_principal_cosine": factor_alignment["minimum_principal_cosine"],
                **row,
            }
            for row in fold_fit_rows
        ]
        payload = {
            "schema_version": "h6_m3_fold_checkpoint_v2",
            "fold_id": fold.fold_id,
            "aligned_components": previous_components,
            "oos_frame": oos_frame,
            "profile_rows": profile_frame,
            "fit_rows": fold_fit_rows,
        }
        _atomic_pickle_dump(payload, checkpoint)
        oos_parts.append(oos_frame)
        profile_parts.append(profile_frame)
        fit_rows.extend(fold_fit_rows)
        if progress:
            elapsed = time.monotonic() - started
            rate = elapsed / fold_number
            eta = rate * (total - fold_number)
            print(
                f"M3 fold {fold_number}/{total} ({fold.fold_id}) checkpointed; "
                f"elapsed {elapsed/60:.1f}m, rough ETA {eta/60:.1f}m"
            )

    if not oos_parts:
        raise RuntimeError("M3 emitted no OOS folds")
    oos = pd.concat(oos_parts, ignore_index=True)
    profiles = pd.concat(profile_parts, ignore_index=True)
    fit_frame = pd.DataFrame(fit_rows)
    baselines = {}
    for row in fit_rows:
        baselines[(str(row["fold_id"]), row["instrument_id"], int(row["horizon"]))] = row["baseline_mean"]
    component_counts = fit_frame.groupby("fold_id").component_count.first()
    inference = build_m3_confirmatory_tests(oos, baselines)
    stability = _build_stability(
        profiles, fit_frame, minimum_period_support_observations,
        minimum_factor_subspace_cosine,
    )
    paths = {
        "oos": _write_frame(oos, output_dir / "oos_factor_scores.parquet"),
        "profiles": _write_frame(profiles, output_dir / "oos_quantile_profiles.parquet"),
        "fits": _write_frame(fit_frame, output_dir / "fold_quantile_fits.parquet"),
        "inference": _write_frame(inference, output_dir / "target_cell_inference.csv"),
        "stability": _write_frame(stability, output_dir / "target_cell_stability.csv"),
    }
    metadata = {
        "schema_version": "h6_m3_run_v1",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "code_commit": _git_commit(),
        "decision_rows": int(len(raw)),
        "fold_count": int(len(folds)),
        "hypotheses": int(len(inference)),
        "component_count_range": [int(component_counts.min()), int(component_counts.max())] if len(component_counts) else None,
        "minimum_factor_alignment_mean_cosine": float(fit_frame.groupby("fold_id").factor_alignment_mean_loading_cosine.first().min()) if len(fit_frame) else None,
        "observed_minimum_factor_subspace_cosine": float(fit_frame.groupby("fold_id").factor_subspace_minimum_principal_cosine.first().min()) if len(fit_frame) else None,
        "alpha": RIDGE_ALPHA,
        "minimum_period_support_observations": minimum_period_support_observations,
        "minimum_factor_subspace_cosine": minimum_factor_subspace_cosine,
        "pca_components_fixed": M3_PCA_COMPONENTS,
        "quantiles": list(QUANTILES),
        "input_fingerprints": manifest["input_fingerprints"],
        "processed_metadata": inputs.processed_metadata,
        "decision_metadata": inputs.decision_metadata,
        "checkpoint_manifest_fingerprint": hashlib.sha256(
            json.dumps(manifest, sort_keys=True).encode("utf-8")
        ).hexdigest(),
        "status": "M3_RAW_P_VALUES_ONLY_FINAL_140_FAMILY_PENDING",
    }
    (output_dir / "run_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(_build_report(metadata, inference, stability, fit_frame), encoding="utf-8")
    return {"oos_frame": oos, "profile_frame": profiles, "fit_frame": fit_frame,
            "inference_frame": inference, "stability_frame": stability,
            "paths": paths, "report": report_path}


def _git_commit():
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
            capture_output=True, text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def run_m3_from_paths(processed_db=DEFAULT_DB, decision_db=DEFAULT_DECISION_DB, **kwargs):
    return run_m3_walk_forward(load_inputs(processed_db, decision_db), **kwargs)
