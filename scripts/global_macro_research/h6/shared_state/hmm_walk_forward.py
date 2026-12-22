from __future__ import annotations

import copy
import hashlib
import json
import os
import pickle
import subprocess
import sys

import scipy
import sklearn
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .coordinates import build_raw_coordinate_panel
from .data import DEFAULT_DB, DEFAULT_DECISION_DB, ROOT, TARGET_IDS, load_inputs
from .eda_states_design import build_eda_design_matrix
from .eda_states_features import build_eda_state_descriptors
from .eda_states_membership import fit_membership_transform, transform_memberships
from .h6_common import (
    build_future_targets,
    monthly_expanding_folds,
    select_profile_training_observations,
    source_anchor_timestamps,
)
from .hmm_alignment import (
    align_centroids,
    project_prior_hmm_a_centroids,
    project_prior_hmm_b_centroids,
    reorder_model_states,
)
from .hmm_inference import build_hmm_confirmatory_tests
from .hmm_inputs import fit_hmm_a, fit_hmm_b, transform_hmm_a_raw, transform_hmm_b
from .hmm_model import (
    HMM_COVARIANCE_FLOOR,
    HMM_MAX_ITER,
    HMM_MIN_TRAIN_STATE_ESS,
    HMM_MIN_TRAIN_STATE_MASS,
    HMM_SEEDS,
    HMM_TOL,
    fit_diagonal_hmm,
)
from .hmm_profiles import build_hmm_stability
from .hmm_report import build_hmm_report
from .hmm_sequences import contiguous_runs, filter_with_gaps


DEFAULT_OUTPUT = ROOT / "data" / "gm_dataset" / "h6_shared_state" / "hmm"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_hmm_report.md"
BRANCHES = ("HMM-A", "HMM-B")
STATE_COUNTS = (2, 3)


def _git_commit():
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _fingerprint(frame):
    values = pd.util.hash_pandas_object(frame, index=True).to_numpy().tobytes()
    return hashlib.sha256(values).hexdigest()


def _write_frame(frame, path):
    """Write according to the requested artifact suffix.

    CSV-named artifacts must contain CSV bytes. Parquet is attempted only for
    .parquet paths; when no parquet engine is available, fall back to a
    sibling .csv and remove stale counterpart files.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    csv_path = path.with_suffix(".csv")
    parquet_path = path.with_suffix(".parquet")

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


def _atomic_pickle_dump(value, path):
    """Persist one completed fold without exposing a partial checkpoint."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("wb") as handle:
        pickle.dump(value, handle, protocol=pickle.HIGHEST_PROTOCOL)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


def _implementation_fingerprint():
    """Hash production modules so dirty edits and code changes invalidate resume."""
    module_dir = Path(__file__).resolve().parent
    digest = hashlib.sha256()
    for source_path in sorted(module_dir.glob("*.py")):
        if source_path.parent.name == "tests":
            continue
        digest.update(source_path.name.encode("utf-8"))
        digest.update(source_path.read_bytes())
    return digest.hexdigest()


def _checkpoint_manifest(raw_a, raw_b, targets, folds):
    return {
        "schema_version": "h6_hmm_fold_checkpoint_v1",
        "implementation_fingerprint": _implementation_fingerprint(),
        "input_fingerprints": {
            "m0_coordinates": _fingerprint(raw_a),
            "eda_descriptors": _fingerprint(raw_b),
            "targets": _fingerprint(targets),
        },
        "folds": [
            {
                "fold_id": fold.fold_id,
                "train_cutoff": fold.train_cutoff,
                "test_start": fold.test_start,
                "test_end": fold.test_end,
                "train_rows": int(len(fold.train_indices)),
                "oos_rows": int(len(fold.test_indices)),
            }
            for fold in folds
        ],
        "model_config": {
            "branches": list(BRANCHES),
            "state_counts": list(STATE_COUNTS),
            "seeds": list(HMM_SEEDS),
            "max_iter": HMM_MAX_ITER,
            "tolerance": HMM_TOL,
            "covariance_floor": HMM_COVARIANCE_FLOOR,
            "minimum_train_state_mass": HMM_MIN_TRAIN_STATE_MASS,
            "minimum_train_state_ess": HMM_MIN_TRAIN_STATE_ESS,
        },
        "library_versions": {
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "scikit_learn": sklearn.__version__,
        },
    }


def _validate_checkpoint_prefix(checkpoint_dir, fold_count):
    """Reject later-fold checkpoints when an earlier dependency is missing."""
    missing_seen = False
    for fold_number in range(1, int(fold_count) + 1):
        exists = (Path(checkpoint_dir) / f"fold_{fold_number:04d}.pkl").exists()
        if not exists:
            missing_seen = True
        elif missing_seen:
            raise ValueError(
                "Non-contiguous HMM checkpoint set: a later fold exists after a missing fold. "
                "Refusing to resume because state alignment depends on the immediately prior fold."
            )


def _load_fold_checkpoint(path, expected_fold_id):
    with Path(path).open("rb") as handle:
        payload = pickle.load(handle)
    if payload.get("schema_version") != "h6_hmm_fold_checkpoint_v1":
        raise ValueError(f"Unsupported HMM checkpoint schema: {path}")
    if payload.get("fold_id") != expected_fold_id:
        raise ValueError(f"HMM checkpoint fold mismatch: expected {expected_fold_id}")
    required = {
        "oos_parts", "fit_rows", "transform_rows", "alignment_rows",
        "train_models", "previous_models",
    }
    if not required.issubset(payload):
        raise ValueError(f"Incomplete HMM fold checkpoint: {path}")
    expected_counts = {
        "oos_parts": len(BRANCHES) * len(STATE_COUNTS),
        "fit_rows": len(BRANCHES) * len(STATE_COUNTS),
        "transform_rows": len(BRANCHES) * len(STATE_COUNTS),
        "alignment_rows": len(BRANCHES) * len(STATE_COUNTS),
    }
    for key, expected in expected_counts.items():
        if len(payload[key]) != expected:
            raise ValueError(
                f"Invalid HMM checkpoint {path}: {key} has {len(payload[key])} rows, "
                f"expected {expected}"
            )
    return payload


def _attach_fold_data(memberships, target_frame, anchors, fold, indices, dates, date_to_index):
    frame = memberships.drop(
        columns=[f"{iid}__source_anchor" for iid in TARGET_IDS], errors="ignore"
    ).copy()
    extras = {
        column: target_frame.iloc[indices][column].to_numpy()
        for column in target_frame.columns
        if column != "decision_date"
    }
    for iid in TARGET_IDS:
        values = np.asarray(anchors[iid], dtype=object)
        if len(values) != len(target_frame):
            raise ValueError(f"Source anchor grid length mismatch for {iid}")
        extras[f"{iid}__source_anchor"] = values[indices]

    date_values = dates.astype(str).to_numpy()
    timestamps = pd.to_datetime(date_values)
    periods = np.select(
        [
            timestamps < pd.Timestamp("2020-01-01"),
            timestamps < pd.Timestamp("2022-01-01"),
            timestamps < pd.Timestamp("2024-01-01"),
        ],
        ["pre_2020", "2020_2021", "2022_2023"],
        default="2024_onward",
    )
    metadata = pd.DataFrame(
        {
            "fold_id": np.full(len(frame), fold.fold_id),
            "first_oos_date": np.full(len(frame), fold.test_start),
            "decision_index": np.fromiter(
                (date_to_index[value] for value in date_values),
                dtype=np.int64,
                count=len(date_values),
            ),
            "period": periods,
        }
    )
    result = pd.concat(
        [frame.reset_index(drop=True), pd.DataFrame(extras), metadata], axis=1
    )
    if not result.columns.is_unique:
        raise RuntimeError("HMM fold panel contains duplicate column labels")
    return result


def _fit_target_models(train_panel, k, branch, posterior):
    """Fit fold-local incremental OLS models; retain compact fits only."""
    enriched = train_panel.copy()
    for state in range(k - 1):
        enriched[f"hmm__posterior_state_{state}"] = posterior[:, state]
    source_design = build_eda_design_matrix(enriched, k)
    for column in source_design.columns:
        if column != "design_available":
            enriched[column] = source_design[column].to_numpy()

    records = {}
    source_columns = [
        column for column in enriched.columns if column.startswith("src__")
    ]
    feature_names = source_columns + [
        f"hmm__posterior_state_{state}" for state in range(k - 1)
    ]
    fold_id = str(enriched["fold_id"].iloc[0])
    first_oos_date = str(enriched["first_oos_date"].iloc[0])

    for iid in TARGET_IDS:
        for horizon in (5, 20):
            selected = select_profile_training_observations(
                enriched, iid, horizon, first_oos_date
            )
            target_key = f"{iid}__H{horizon}"
            y_all = pd.to_numeric(selected[target_key], errors="coerce").to_numpy(dtype=float)
            baseline = float(np.nanmean(y_all)) if np.isfinite(y_all).any() else np.nan
            x_all = selected[feature_names].to_numpy(dtype=float)
            valid = np.isfinite(y_all) & np.isfinite(x_all).all(axis=1)
            y, x = y_all[valid], x_all[valid]
            matrix = (
                np.column_stack([np.ones(len(y)), x])
                if len(y)
                else np.empty((0, len(feature_names) + 1))
            )
            status = (
                "FITTED"
                if len(y) > matrix.shape[1]
                and np.linalg.matrix_rank(matrix) == matrix.shape[1]
                else "RANK_OR_SAMPLE_FAILURE"
            )
            beta = np.linalg.lstsq(matrix, y, rcond=None)[0] if status == "FITTED" else None
            records[(branch, fold_id, k, iid, horizon)] = {
                "baseline": baseline,
                "beta": beta,
                "status": status,
                "n": int(len(y)),
                "feature_names": feature_names,
            }
    return records


def run_hmm_walk_forward(
    inputs=None,
    *,
    output_dir=DEFAULT_OUTPUT,
    report_path=DEFAULT_REPORT,
    progress=True,
):
    """Run the registered matched HMM-A/HMM-B monthly expanding WF."""
    if inputs is None:
        inputs = load_inputs(DEFAULT_DB, DEFAULT_DECISION_DB)

    raw_a = build_raw_coordinate_panel(inputs)
    raw_b = build_eda_state_descriptors(inputs)
    targets = build_future_targets(inputs)
    anchors = source_anchor_timestamps(inputs, inputs.decision_dates)
    dates = raw_b["decision_date"].astype(str)
    if dates.tolist() != targets["decision_date"].astype(str).tolist():
        raise ValueError("HMM inputs and targets must share the exact canonical decision grid")
    folds = monthly_expanding_folds(dates)
    if not folds:
        raise ValueError("At least two calendar months with prior training history are required")
    date_to_index = {value: index for index, value in enumerate(dates)}

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    oos_parts = []
    fit_rows = []
    transform_rows = []
    alignment_rows = []
    train_models = {}
    previous_models = {}
    checkpoint_dir = output_dir / "checkpoints"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = checkpoint_dir / "manifest.json"
    manifest = _checkpoint_manifest(raw_a, raw_b, targets, folds)
    if manifest_path.exists():
        existing_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if existing_manifest != manifest:
            raise ValueError(
                "HMM checkpoint manifest does not match current inputs, code, libraries or model config. "
                "Use a new output directory for a fresh run; checkpoints were not overwritten."
            )
    else:
        temporary_manifest = manifest_path.with_suffix(".json.tmp")
        temporary_manifest.write_text(
            json.dumps(manifest, indent=2, default=str), encoding="utf-8"
        )
        os.replace(temporary_manifest, manifest_path)
    _validate_checkpoint_prefix(checkpoint_dir, len(folds))

    for fold_number, fold in enumerate(folds, start=1):
        checkpoint_path = checkpoint_dir / f"fold_{fold_number:04d}.pkl"
        if checkpoint_path.exists():
            payload = _load_fold_checkpoint(checkpoint_path, fold.fold_id)
            oos_parts.extend(payload["oos_parts"])
            fit_rows.extend(payload["fit_rows"])
            transform_rows.extend(payload["transform_rows"])
            alignment_rows.extend(payload["alignment_rows"])
            train_models.update(payload["train_models"])
            previous_models = payload["previous_models"]
            if progress:
                print(
                    f"HMM fold {fold_number}/{len(folds)} ({fold.fold_id}) "
                    f"restored from checkpoint"
                )
            continue

        oos_start = len(oos_parts)
        fit_start = len(fit_rows)
        transform_start = len(transform_rows)
        alignment_start = len(alignment_rows)
        train_models_before = set(train_models)
        train_indices, oos_indices = fold.train_indices, fold.test_indices
        train_b = raw_b.iloc[train_indices].reset_index(drop=True)
        oos_b = raw_b.iloc[oos_indices].reset_index(drop=True)

        membership_transform = fit_membership_transform(train_b)
        train_memberships = transform_memberships(train_b, membership_transform)
        oos_memberships = transform_memberships(oos_b, membership_transform)
        train_panel = _attach_fold_data(
            train_memberships, targets, anchors, fold, train_indices,
            train_memberships["decision_date"], date_to_index,
        )
        oos_panel = _attach_fold_data(
            oos_memberships, targets, anchors, fold, oos_indices,
            oos_memberships["decision_date"], date_to_index,
        )

        train_a_raw = raw_a.iloc[train_indices].reset_index(drop=True)
        oos_a_raw = raw_a.iloc[oos_indices].reset_index(drop=True)

        for branch in BRANCHES:
            transform_error = None
            try:
                if branch == "HMM-A":
                    transform, train_x = fit_hmm_a(train_a_raw)
                    oos_x = transform_hmm_a_raw(oos_a_raw, transform)
                    input_columns = transform.output_columns
                    transform_metadata = {
                        "m0_medians": transform.m0_scaler.medians,
                        "m0_iqrs": transform.m0_scaler.iqrs,
                        "m0_valid": transform.m0_scaler.valid,
                        "pca_input_columns": transform.columns,
                        "pca_components": transform.pca.components_.tolist(),
                        "pca_mean": transform.pca.mean_.tolist(),
                        "pca_explained_variance_ratio": transform.pca.explained_variance_ratio_.tolist(),
                    }
                else:
                    transform, train_x = fit_hmm_b(train_b)
                    oos_x = transform_hmm_b(oos_b, transform)
                    input_columns = transform.output_columns
                    transform_metadata = {
                        "medians": transform.medians.tolist(),
                        "scales": transform.scales.tolist(),
                    }
            except (ValueError, FloatingPointError, np.linalg.LinAlgError) as error:
                transform = None
                train_x = np.full((len(train_b), 1), np.nan)
                oos_x = np.full((len(oos_b), 1), np.nan)
                input_columns = []
                transform_metadata = {"error": f"{type(error).__name__}: {error}"}
                transform_error = str(error)
            for k in STATE_COUNTS:
                train_valid = np.isfinite(train_x).all(axis=1)
                oos_valid = np.isfinite(oos_x).all(axis=1)
                train_positions = train_panel["decision_index"].to_numpy(dtype=int)[train_valid]
                oos_positions = oos_panel["decision_index"].to_numpy(dtype=int)[oos_valid]
                train_observations = train_x[train_valid]
                oos_observations = oos_x[oos_valid]
                lengths = [len(run) for run in contiguous_runs(train_positions)]
                try:
                    model = (
                        fit_diagonal_hmm(train_observations, lengths, k)
                        if len(train_observations) and transform_error is None
                        else None
                    )
                except (ValueError, FloatingPointError, np.linalg.LinAlgError):
                    model = None

                mapping = list(range(k))
                cost_matrix = None
                if model is not None and (branch, k) in previous_models:
                    previous_model, previous_transform = previous_models[(branch, k)]
                    projected_previous = (
                        project_prior_hmm_a_centroids(
                            previous_model, previous_transform, transform
                        )
                        if branch == "HMM-A"
                        else project_prior_hmm_b_centroids(
                            previous_model, previous_transform, transform
                        )
                    )
                    mapping, cost_matrix = align_centroids(projected_previous, model.means_)
                    model = reorder_model_states(model, mapping)

                if model is not None:
                    previous_models[(branch, k)] = (
                        copy.deepcopy(model),
                        copy.deepcopy(transform),
                    )
                    fit_status = "FITTED"
                    train_posterior = model.filter_sequences(train_observations, lengths)
                    final_posterior = train_posterior[-1] if len(train_posterior) else None
                    final_position = int(train_positions[-1]) if len(train_positions) else None
                    oos_posterior, resets, reset_reasons, _, _ = filter_with_gaps(
                        model,
                        oos_observations,
                        oos_positions,
                        initial_posterior=final_posterior,
                        previous_position=final_position,
                        initial_distribution=model.startprob_,
                    )
                    train_mass = train_posterior.mean(axis=0).tolist()
                    train_ess = [
                        float(np.sum(train_posterior[:, state]) ** 2
                              / np.sum(train_posterior[:, state] ** 2))
                        for state in range(k)
                    ]
                    train_state_support = [
                        bool(train_mass[state] >= HMM_MIN_TRAIN_STATE_MASS
                             and train_ess[state] >= HMM_MIN_TRAIN_STATE_ESS)
                        for state in range(k)
                    ]
                    fit_rows.append(
                        {
                            "fold_id": fold.fold_id,
                            "branch": branch,
                            "k": k,
                            "status": fit_status,
                            "converged": model.converged_,
                            "iterations": model.n_iter_,
                            "train_log_likelihood": model.log_likelihood_,
                            "n_train": len(train_observations),
                            "n_train_sequences": len(lengths),
                            "train_state_mass": train_mass,
                            "train_state_ess": train_ess,
                            "train_state_support": train_state_support,
                            "train_state_support_pass": bool(all(train_state_support)),
                            "minimum_train_state_mass": float(min(train_mass)),
                            "minimum_train_state_ess": float(min(train_ess)),
                            "startprob": model.startprob_.tolist(),
                            "transition_matrix": model.transmat_.tolist(),
                            "means": model.means_.tolist(),
                            "covariances": model.covars_.tolist(),
                            "current_to_canonical": mapping,
                        }
                    )
                    train_enriched = train_panel.copy()
                    train_posterior_full = np.full((len(train_panel), k), np.nan)
                    train_posterior_full[np.flatnonzero(train_valid)] = train_posterior
                    for state in range(k):
                        train_enriched[f"hmm__posterior_state_{state}"] = train_posterior_full[:, state]
                    train_models.update(
                        _fit_target_models(train_enriched, k, branch, train_posterior_full)
                    )
                else:
                    fit_status = "INVALID_TRANSFORM" if transform_error is not None else "INVALID_NO_CONVERGED_START"
                    oos_posterior = np.full((len(oos_observations), k), np.nan)
                    resets = np.ones(len(oos_observations), dtype=bool)
                    reset_reasons = np.full(len(oos_observations), "INVALID_FIT", dtype=object)
                    fit_rows.append(
                        {
                            "fold_id": fold.fold_id,
                            "branch": branch,
                            "k": k,
                            "status": fit_status,
                            "converged": False,
                            "iterations": 0,
                            "train_log_likelihood": np.nan,
                            "n_train": len(train_observations),
                            "n_train_sequences": len(lengths),
                        }
                    )

                panel = oos_panel.copy()
                source_design = build_eda_design_matrix(panel, k)
                for column in source_design.columns:
                    if column != "design_available":
                        panel[column] = source_design[column].to_numpy()
                posterior_full = np.full((len(panel), k), np.nan)
                reset_full = np.ones(len(panel), dtype=bool)
                reason_full = np.full(len(panel), "INPUT_UNAVAILABLE", dtype=object)
                posterior_full[np.flatnonzero(oos_valid)] = oos_posterior
                reset_full[np.flatnonzero(oos_valid)] = resets
                reason_full[np.flatnonzero(oos_valid)] = reset_reasons
                for state in range(k):
                    panel[f"hmm__posterior_state_{state}"] = posterior_full[:, state]
                panel["hmm_fit_status"] = fit_status
                panel["hmm_reset"] = reset_full
                panel["hmm_reset_reason"] = reason_full
                panel["hmm_branch"] = branch
                panel["k"] = k
                oos_parts.append(panel)

                alignment_rows.append(
                    {
                        "fold_id": fold.fold_id,
                        "branch": branch,
                        "k": k,
                        "current_to_canonical": mapping,
                        "cost_matrix": cost_matrix.tolist() if cost_matrix is not None else None,
                        "alignment_status": (
                            "ALIGNED" if cost_matrix is not None
                            else "INITIAL_CANONICAL_FIT" if model is not None
                            else "INVALID_FIT"
                        ),
                    }
                )
                transform_rows.append(
                    {
                        "fold_id": fold.fold_id,
                        "branch": branch,
                        "k": k,
                        "input_columns": input_columns,
                        "transform_metadata": transform_metadata,
                        "fit_status": fit_status,
                    }
                )

            if transform is not None:
                del transform
            del train_x, oos_x

        fold_train_models = {
            key: value for key, value in train_models.items()
            if key not in train_models_before
        }
        _atomic_pickle_dump(
            {
                "schema_version": "h6_hmm_fold_checkpoint_v1",
                "fold_id": fold.fold_id,
                "oos_parts": oos_parts[oos_start:],
                "fit_rows": fit_rows[fit_start:],
                "transform_rows": transform_rows[transform_start:],
                "alignment_rows": alignment_rows[alignment_start:],
                "train_models": fold_train_models,
                "previous_models": previous_models,
            },
            checkpoint_path,
        )
        if progress:
            print(
                f"HMM fold {fold_number}/{len(folds)} ({fold.fold_id}) complete "
                f"and checkpointed"
            )
        del train_b, oos_b, train_panel, oos_panel
        del train_memberships, oos_memberships, train_a_raw, oos_a_raw

    if not oos_parts:
        raise RuntimeError("HMM walk-forward emitted no OOS panels")
    oos = pd.concat(oos_parts, ignore_index=True)

    inference_parts = []
    for branch in BRANCHES:
        branch_frame = oos[oos["hmm_branch"] == branch]
        baselines = {
            (fold_id, k, iid, horizon): fit["baseline"]
            for (model_name, fold_id, k, iid, horizon), fit in train_models.items()
            if model_name == branch
        }
        inference_parts.append(build_hmm_confirmatory_tests(branch_frame, baselines, branch))
    inference = pd.concat(inference_parts, ignore_index=True)
    if len(inference) != 80 or inference["test_id"].duplicated().any():
        raise RuntimeError("Matched HMM branches must emit exactly 80 unique hypotheses")

    support_parts = []
    stability_parts = []
    for branch in BRANCHES:
        support, stability = build_hmm_stability(oos, train_models, branch)
        support_parts.append(support)
        stability_parts.append(stability)
    support_frame = pd.concat(support_parts, ignore_index=True)
    stability_frame = pd.concat(stability_parts, ignore_index=True)

    paths = {}
    paths["oos"] = _write_frame(oos, output_dir / "oos_filtered_posteriors.parquet")
    paths["fits"] = _write_frame(pd.DataFrame(fit_rows), output_dir / "fold_hmm_fits.parquet")
    paths["transforms"] = _write_frame(pd.DataFrame(transform_rows), output_dir / "fold_transforms.parquet")
    paths["alignment"] = _write_frame(pd.DataFrame(alignment_rows), output_dir / "state_alignment.parquet")
    paths["inference"] = _write_frame(inference, output_dir / "target_cell_inference.csv")
    paths["support"] = _write_frame(support_frame, output_dir / "source_state_support.csv")
    paths["stability"] = _write_frame(stability_frame, output_dir / "target_cell_stability.csv")

    metadata = {
        "schema_version": "h6_hmm_run_v1",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "code_commit": _git_commit(),
        "decision_rows": int(len(raw_b)),
        "fold_count": int(len(folds)),
        "folds": [
            {"fold_id": fold.fold_id, "train_cutoff": fold.train_cutoff,
             "test_start": fold.test_start, "test_end": fold.test_end}
            for fold in folds
        ],
        "library_versions": {
            "python": sys.version.split()[0], "numpy": np.__version__,
            "pandas": pd.__version__, "scipy": scipy.__version__,
            "scikit_learn": sklearn.__version__,
        },
        "branches": list(BRANCHES),
        "hypotheses": int(len(inference)),
        "seeds": list(HMM_SEEDS),
        "max_iter": HMM_MAX_ITER,
        "tolerance": HMM_TOL,
        "covariance_floor": HMM_COVARIANCE_FLOOR,
        "minimum_train_state_mass": HMM_MIN_TRAIN_STATE_MASS,
        "minimum_train_state_ess": HMM_MIN_TRAIN_STATE_ESS,
        "input_fingerprints": {
            "m0_coordinates": _fingerprint(raw_a),
            "eda_descriptors": _fingerprint(raw_b),
            "targets": _fingerprint(targets),
        },
        "status": "HMM_RAW_P_VALUES_ONLY_FINAL_140_FAMILY_INCOMPLETE",
    }
    (output_dir / "run_metadata.json").write_text(
        json.dumps(metadata, indent=2, default=str), encoding="utf-8"
    )
    report_path = Path(report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(build_hmm_report(output_dir), encoding="utf-8")

    return {
        "oos": paths["oos"],
        "fits": paths["fits"],
        "transforms": paths["transforms"],
        "alignment": paths["alignment"],
        "inference": paths["inference"],
        "support": paths["support"],
        "stability": paths["stability"],
        "report": report_path,
        "inference_frame": inference,
        "stability_frame": stability_frame,
    }


def run_hmm_from_paths(
    processed_db=DEFAULT_DB,
    decision_db=DEFAULT_DECISION_DB,
    **kwargs,
):
    return run_hmm_walk_forward(
        load_inputs(processed_db, decision_db),
        **kwargs,
    )
