from __future__ import annotations

import json
import hashlib
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .data import DEFAULT_DB, DEFAULT_DECISION_DB, ROOT, TARGET_IDS, load_inputs
from .eda_states_design import build_eda_design_matrix
from .eda_states_features import build_eda_state_descriptors
from .eda_states_inference import build_eda_confirmatory_tests
from .eda_states_membership import fit_membership_transform, transform_memberships
from .eda_states_profiles import build_eda_stability, build_eda_train_fits, build_eda_train_profiles
from .h6_common import build_future_targets, monthly_expanding_folds, source_anchor_timestamps

DEFAULT_OUTPUT = ROOT / "data" / "gm_dataset" / "h6_shared_state" / "eda_states"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_eda_states_report.md"
HORIZONS = (5, 20)
STATE_COUNTS = (2, 3)


def _frame_fingerprint(frame: pd.DataFrame) -> str:
    payload = pd.util.hash_pandas_object(frame, index=True).to_numpy().tobytes()
    return hashlib.sha256(payload).hexdigest()


def _git_commit() -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT,
            check=True, capture_output=True, text=True,
        )
        return result.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _write_frame(frame: pd.DataFrame, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".parquet":
        try:
            frame.to_parquet(path, index=False)
            return path
        except (ImportError, ValueError):
            path = path.with_suffix(".csv")
    frame.to_csv(path, index=False)
    return path


def _add_design_columns(frame: pd.DataFrame, k: int) -> pd.DataFrame:
    design = build_eda_design_matrix(frame, k)
    # Add k and the complete design as one block. Do not insert k into the
    # already-wide membership panel (which can itself be fragmented).
    design.index = frame.index
    metadata = pd.DataFrame({"k": np.full(len(frame), k, dtype=np.int8)}, index=frame.index)
    return pd.concat([frame, metadata, design], axis=1)


class _Progress:
    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self.last = -1

    def update(self, percent: float, label: str) -> None:
        if not self.enabled:
            return
        value = max(0, min(100, int(percent)))
        if value == self.last and value != 100:
            return
        self.last = value
        width = 32
        filled = int(width * value / 100)
        bar = "#" * filled + "-" * (width - filled)
        sys.stderr.write(f"\r[{bar}] {value:3d}%  {label[:48]:48s}")
        if value >= 100:
            sys.stderr.write("\n")
        sys.stderr.flush()


def run_eda_states_walk_forward(
    inputs=None,
    *,
    raw_descriptors: pd.DataFrame | None = None,
    targets: pd.DataFrame | None = None,
    source_anchors: dict[str, np.ndarray] | None = None,
    output_dir: Path = DEFAULT_OUTPUT,
    report_path: Path = DEFAULT_REPORT,
    progress: bool = True,
) -> dict:
    """Run the registered EDA-States WF. This function is not called by tests implicitly."""
    bar = _Progress(progress)
    bar.update(0, "initializing")
    if raw_descriptors is None:
        if inputs is None:
            inputs = load_inputs(DEFAULT_DB, DEFAULT_DECISION_DB)
        raw_descriptors = build_eda_state_descriptors(inputs, progress_callback=lambda done, total: bar.update(2 + 13 * done / max(total, 1), f"building PIT descriptors {done}/{total}"))
    if targets is None or source_anchors is None:
        if inputs is None:
            raise ValueError("Provide inputs or both targets and source_anchors")
        if targets is None:
            targets = build_future_targets(inputs)
        if source_anchors is None:
            source_anchors = source_anchor_timestamps(inputs, inputs.decision_dates)

    raw = raw_descriptors.copy().reset_index(drop=True)
    target_frame = targets.copy()
    if raw["decision_date"].astype(str).tolist() != target_frame["decision_date"].astype(str).tolist():
        raise ValueError("Descriptor and target panels must share the exact canonical decision grid")
    if raw["decision_date"].duplicated().any():
        raise ValueError("Canonical decision grid contains duplicate dates")
    date_to_index = {date: i for i, date in enumerate(raw["decision_date"].astype(str))}
    folds = monthly_expanding_folds(raw["decision_date"].astype(str))
    if not folds:
        raise ValueError("At least two calendar months with prior training history are required")

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    reference_dir = output_dir / "ecdf_references"
    reference_dir.mkdir(parents=True, exist_ok=True)

    oos_parts, train_profile_parts, transform_metadata = [], [], []
    train_fits: dict[tuple, dict] = {}
    bar.update(15, f"starting {len(folds)} expanding folds")
    for fold_number, fold in enumerate(folds, start=1):
        fold_start = 15 + 58 * (fold_number - 1) / len(folds)
        bar.update(fold_start, f"fold {fold_number}/{len(folds)}: ECDF + memberships")
        train_raw = raw.iloc[fold.train_indices].reset_index(drop=True)
        oos_raw = raw.iloc[fold.test_indices].reset_index(drop=True)
        transform = fit_membership_transform(train_raw)
        sample_counts = transform.sample_counts
        reference_path = reference_dir / f"fold_{fold.fold_id}.npz"
        np.savez_compressed(
            reference_path,
            **{
                f"{iid}__{name}": values
                for iid, refs in transform.references.items()
                for name, values in refs.items()
            },
        )
        train_memberships = transform_memberships(train_raw, transform)
        oos_memberships = transform_memberships(oos_raw, transform)
        train_dates = train_memberships["decision_date"].astype(str)
        oos_dates = oos_memberships["decision_date"].astype(str)
        # Descriptor membership construction no longer needs the raw fold slices.
        del train_raw, oos_raw
        # The target panel shares the exact canonical grid. Attach columns by
        # positional fold indices instead of a wide merge that duplicates the
        # already-wide membership frame at peak memory.
        train_targets = target_frame.iloc[fold.train_indices]
        oos_targets = target_frame.iloc[fold.test_indices]
        # Attach targets, source anchors, and fold metadata as consolidated
        # column blocks. Repeated frame[column] assignments fragment these
        # already-wide membership panels and slow every downstream operation.
        target_columns = [
            column for column in target_frame.columns if column != "decision_date"
        ]
        train_extra = {
            column: train_targets[column].to_numpy() for column in target_columns
        }
        oos_extra = {
            column: oos_targets[column].to_numpy() for column in target_columns
        }
        del train_targets, oos_targets
        for iid in TARGET_IDS:
            anchor_values = np.asarray(source_anchors[iid], dtype=object)
            if len(anchor_values) != len(raw):
                raise ValueError(f"Source anchor grid length mismatch for {iid}")
            train_extra[f"{iid}__source_anchor"] = anchor_values[fold.train_indices]
            oos_extra[f"{iid}__source_anchor"] = anchor_values[fold.test_indices]

        def _fold_metadata(dates: pd.Series) -> pd.DataFrame:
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
            return pd.DataFrame({
                "fold_id": np.full(len(date_values), fold.fold_id),
                "first_oos_date": np.full(len(date_values), fold.test_start),
                "decision_index": np.fromiter(
                    (date_to_index[value] for value in date_values),
                    dtype=np.int64, count=len(date_values),
                ),
                "period": periods,
            })

        # Raw descriptor panels already carry source-anchor columns. Replace
        # those with the canonical anchor arrays supplied to this runner rather
        # than concatenating a second column with the same label.
        anchor_columns = [f"{iid}__source_anchor" for iid in TARGET_IDS]
        train_memberships = train_memberships.drop(columns=anchor_columns, errors="ignore")
        oos_memberships = oos_memberships.drop(columns=anchor_columns, errors="ignore")
        train_memberships = pd.concat(
            [train_memberships, pd.DataFrame(train_extra, index=train_memberships.index),
             _fold_metadata(train_dates)],
            axis=1,
        )
        oos_memberships = pd.concat(
            [oos_memberships, pd.DataFrame(oos_extra, index=oos_memberships.index),
             _fold_metadata(oos_dates)],
            axis=1,
        )
        if not train_memberships.columns.is_unique or not oos_memberships.columns.is_unique:
            raise RuntimeError("Fold panel contains duplicate column labels after assembly")
        for k in STATE_COUNTS:
            # Keep expanding train data fold-local. Persist only compact fits/profiles;
            # never append the full train panel to a cross-fold list.
            train_k = _add_design_columns(train_memberships, k)
            oos_k = _add_design_columns(oos_memberships, k)
            train_fits.update(build_eda_train_fits(train_k))
            train_profile_parts.append(build_eda_train_profiles(train_k, train_fits))
            oos_parts.append(oos_k)
            del train_k, oos_k
        bar.update(15 + 58 * fold_number / len(folds), f"completed fold {fold_number}/{len(folds)}")
        del train_memberships, oos_memberships, transform
        transform_metadata.append({
            "fold_id": fold.fold_id, "train_cutoff": fold.train_cutoff,
            "test_start": fold.test_start, "test_end": fold.test_end,
            "sample_counts": sample_counts,
            "ecdf_reference_file": str(reference_path.relative_to(output_dir)),
        })

    bar.update(74, "assembling OOS panels")
    oos_frame = pd.concat(oos_parts, ignore_index=True)
    train_profiles = pd.concat(train_profile_parts, ignore_index=True)
    baselines = {
        (fold_id, iid, horizon): fit["baseline"]
        for (fold_id, _k, iid, horizon), fit in train_fits.items()
        if np.isfinite(fit.get("baseline", np.nan))
    }
    bar.update(77, "running 40 HAC inference cells")
    inference = build_eda_confirmatory_tests(oos_frame, baselines)
    bar.update(84, "computing source ESS and stability gates")
    source_support, stability = build_eda_stability(oos_frame, train_fits)
    bar.update(96, "writing artifacts and report")

    raw_path = _write_frame(raw, output_dir / "raw_descriptors.parquet")
    membership_path = _write_frame(
        oos_frame.assign(partition="oos"), output_dir / "fold_memberships.parquet"
    )
    train_profile_path = _write_frame(train_profiles, output_dir / "fold_train_profiles.parquet")
    support_path = _write_frame(source_support, output_dir / "source_state_support.parquet")
    inference_path = _write_frame(inference, output_dir / "target_cell_inference.csv")
    stability_path = _write_frame(stability, output_dir / "target_cell_stability.csv")
    metadata = {
        "schema_version": "eda_states_run_v1",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "code_commit": _git_commit(),
        "input_fingerprints": {
            "raw_descriptors_sha256": _frame_fingerprint(raw),
            "targets_sha256": _frame_fingerprint(target_frame),
        },
        "decision_rows": int(len(raw)), "fold_count": int(len(folds)),
        "folds": transform_metadata,
        "registered_eda_hypotheses": 40,
        "real_data_execution": bool(inputs is not None),
        "status": "RAW_P_VALUES_ONLY_PROSPECTIVE_FAMILY_INCOMPLETE",
    }
    metadata_path = output_dir / "run_metadata.json"
    metadata_path.write_text(json.dumps(metadata, indent=2, sort_keys=True), encoding="utf-8")

    report = [
        "# H6 EDA-States — walk-forward report", "",
        f"- Canonical decision rows: {len(raw)}",
        f"- Monthly expanding folds: {len(folds)}",
        f"- EDA hypotheses emitted: {len(inference)} / 40",
        f"- Joint tests with status TESTED: {int((inference.status == 'TESTED').sum())}",
        f"- Source-state support rows: {len(source_support)}",
        f"- Target-cell stability rows: {len(stability)}",
        "- The prospective 140-test Holm family is not complete; no Holm verdict is reported.",
        "- Memberships are deterministic fuzzy weights from train-only ECDF ranks, not posterior probabilities.",
        "- H5/H20 outcomes are future targets and are not used in descriptor or membership construction.",
        "- This report describes conditional association only, not causality or a trading signal.",
        "",
        "| K | Target cells | Statistical tests | Stability passes |",
        "|---:|---:|---:|---:|",
    ]
    for k in STATE_COUNTS:
        tests_k = inference[inference.k == k]
        stable_k = stability[stability.k == k]
        report.append(
            f"| {k} | {len(tests_k)} | {int((tests_k.status == 'TESTED').sum())} | "
            f"{int(stable_k.target_cell_stability_pass.sum()) if len(stable_k) else 0} |"
        )
    report += ["", "## Artifacts", ""]
    for path in (raw_path, membership_path, train_profile_path, support_path, inference_path, stability_path, metadata_path):
        report.append(f"- {path.name}")
    report_path = Path(report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")
    bar.update(100, "complete")
    return {
        "raw_descriptors": raw_path, "fold_memberships": membership_path,
        "train_profiles": train_profile_path, "source_support": support_path,
        "inference": inference_path, "stability": stability_path,
        "metadata": metadata_path, "report": report_path,
        "oos_frame": oos_frame, "train_fit_count": len(train_fits),
        "inference_frame": inference, "stability_frame": stability,
    }
