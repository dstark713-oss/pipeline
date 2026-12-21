from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .coordinates import build_raw_coordinate_panel
from .data import DEFAULT_DB, DEFAULT_DECISION_DB, ROOT, TARGET_IDS, load_inputs
from .m1_alignment import align_m1a_fold_centroids, align_m1b_fold_centroids
from .m1_diagnostics import diagnose_gmm_fold
from .m1_features import build_m1b_raw_features
from .m1_models import (
    fit_gmm,
    fit_m1a_pca,
    monthly_expanding_folds,
    prepare_m1a_fold,
    prepare_m1b_fold,
)

BRANCHES = ("M1-A", "M1-B")
STATE_COUNTS = (2, 3)
HORIZONS = (5, 20)
PERIOD_BOUNDS = (
    ("pre_2020", None, "2020-01-01"),
    ("2020_2021", "2020-01-01", "2022-01-01"),
    ("2022_2023", "2022-01-01", "2024-01-01"),
    ("2024_onward", "2024-01-01", None),
)
DEFAULT_OUTPUT = ROOT / "data" / "gm_dataset" / "h6_shared_state" / "m1_walk_forward"


def _compose_state_mapping(
    canonical_to_previous: np.ndarray,
    previous_to_current: np.ndarray,
) -> np.ndarray:
    """Compose canonical-state -> previous-fold with previous -> current mapping."""
    canonical = np.asarray(canonical_to_previous, dtype=int)
    transition = np.asarray(previous_to_current, dtype=int)
    if canonical.ndim != 1 or transition.ndim != 1:
        raise ValueError("State mappings must be one-dimensional")
    if len(canonical) != len(transition):
        raise ValueError("State mappings must have equal dimensions")
    expected = np.arange(len(transition))
    if not np.array_equal(np.sort(transition), expected):
        raise ValueError("Previous-to-current mapping must be a permutation")
    if not np.array_equal(np.sort(canonical), expected):
        raise ValueError("Canonical-to-previous mapping must be a permutation")
    return transition[canonical]


def _period_label(date_value: str) -> str:
    date = pd.Timestamp(date_value)
    if date < pd.Timestamp("2020-01-01"):
        return "pre_2020"
    if date < pd.Timestamp("2022-01-01"):
        return "2020_2021"
    if date < pd.Timestamp("2024-01-01"):
        return "2022_2023"
    return "2024_onward"


def _jsonable(value: Any) -> Any:
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, Path):
        return str(value)
    return value


def _fit_fold_models(
    fold,
    m1a_raw: pd.DataFrame,
    m1b_raw: pd.DataFrame,
) -> dict[tuple[str, int], dict]:
    train_a, test_a, train_a_valid, test_a_valid, scaler_a = prepare_m1a_fold(
        m1a_raw.iloc[fold.train_indices], m1a_raw.iloc[fold.test_indices]
    )
    train_b, test_b, train_b_valid, test_b_valid, scaler_b = prepare_m1b_fold(
        m1b_raw.iloc[fold.train_indices], m1b_raw.iloc[fold.test_indices]
    )

    fitted: dict[tuple[str, int], dict] = {}
    pca = fit_m1a_pca(train_a, test_a) if len(train_a) >= 8 else None
    if pca is not None:
        for k in STATE_COUNTS:
            fit_a = fit_gmm(pca.train_scores, pca.test_scores, k)
            fitted[("M1-A", k)] = {
                "fit": fit_a,
                "train_coordinates": pca.train_scores,
                "oos_coordinates": pca.test_scores,
                "scaler": scaler_a,
                "pca": pca,
                "train_valid": train_a_valid,
                "test_valid": test_a_valid,
            }
    if len(train_b) > 3:
        for k in STATE_COUNTS:
            fit_b = fit_gmm(train_b, test_b, k)
            fitted[("M1-B", k)] = {
                "fit": fit_b,
                "train_coordinates": train_b,
                "oos_coordinates": test_b,
                "scaler": scaler_b,
                "pca": None,
                "train_valid": train_b_valid,
                "test_valid": test_b_valid,
            }
    return fitted


def _target_return(
    series,
    decision_date: str,
    horizon: int,
    source_time_ns: np.ndarray,
) -> tuple[float, str | None]:
    """Read the next H continuity-safe changes strictly after the decision timestamp."""
    decision = pd.Timestamp(f"{decision_date[:10]}T00:05:00Z")
    start = int(np.searchsorted(source_time_ns, decision.value, side="right"))
    stop = start + horizon
    if start <= 0 or stop > len(series.changes):
        return np.nan, None
    selected = np.arange(start, stop, dtype=int)
    changes = np.asarray(series.changes, dtype=float)[selected]
    segments = np.asarray(series.segments)[selected[0] - 1:selected[-1] + 1]
    if (
        len(changes) != horizon
        or len(segments) != horizon + 1
        or not np.isfinite(changes).all()
        or not np.all(segments == segments[0])
    ):
        return np.nan, None
    return float(np.sum(changes)), str(series.dates[selected[-1]])


def _source_anchor_timestamps(inputs, decision_dates: np.ndarray) -> dict[str, np.ndarray]:
    """Identify the latest source close strictly before each 00:05 UTC decision."""
    anchors: dict[str, np.ndarray] = {}
    decision_ns = pd.DatetimeIndex(
        pd.to_datetime(
            [f"{str(value)[:10]}T00:05:00Z" for value in decision_dates],
            utc=True,
            errors="raise",
        )
    ).as_unit("ns").asi8
    for instrument_id in TARGET_IDS:
        source_times = pd.DatetimeIndex(
            pd.to_datetime(
                inputs.series[instrument_id].source_times,
                utc=True,
                errors="coerce",
            )
        ).as_unit("ns")
        if source_times.isna().any() or not source_times.is_monotonic_increasing or source_times.has_duplicates:
            raise ValueError(f"Invalid source timestamp sequence for {instrument_id}")
        positions = np.searchsorted(source_times.asi8, decision_ns, side="left") - 1
        values = np.full(len(decision_ns), None, dtype=object)
        valid = positions >= 0
        values[valid] = source_times[positions[valid]].astype(str)
        anchors[instrument_id] = values
    return anchors


def select_profile_training_observations(
    frame: pd.DataFrame,
    instrument_id: str,
    horizon: int,
    first_oos_date: str,
) -> pd.DataFrame:
    """Apply target purge and per-instrument source-close deduplication."""
    target_key = f"{instrument_id}__H{horizon}"
    end_key = f"{target_key}__end_date"
    anchor_key = f"{instrument_id}__source_anchor"
    required = {"decision_date", target_key, end_key, anchor_key}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Profile training frame is missing columns: {sorted(missing)}")
    selected = frame.copy()
    selected[target_key] = pd.to_numeric(selected[target_key], errors="coerce")
    selected["decision_date"] = pd.to_datetime(selected["decision_date"], errors="raise")
    selected[end_key] = pd.to_datetime(selected[end_key], errors="coerce")
    cutoff = pd.Timestamp(first_oos_date)
    selected = selected[
        selected[target_key].notna()
        & selected[end_key].notna()
        & (selected[end_key] < cutoff)
        & selected[anchor_key].notna()
    ].copy()
    # If multiple decision snapshots use the same source close, keep the latest
    # snapshot for this instrument so one target anchor cannot inflate support.
    selected = selected.sort_values("decision_date")
    selected = selected.drop_duplicates(subset=[anchor_key], keep="last")
    return selected.reset_index(drop=True)


def _build_future_targets(inputs) -> pd.DataFrame:
    rows: list[dict] = []
    source_times: dict[str, np.ndarray] = {}
    for instrument_id in TARGET_IDS:
        parsed = pd.DatetimeIndex(
            pd.to_datetime(inputs.series[instrument_id].source_times, utc=True, errors="coerce")
        ).as_unit("ns")
        if parsed.isna().any() or not parsed.is_monotonic_increasing or parsed.has_duplicates:
            raise ValueError(f"Invalid source timestamp sequence for {instrument_id}")
        source_times[instrument_id] = parsed.asi8

    for raw_date in inputs.decision_dates:
        date = str(raw_date)
        row: dict[str, Any] = {"decision_date": date}
        for instrument_id in TARGET_IDS:
            series = inputs.series[instrument_id]
            for horizon in HORIZONS:
                value, end_date = _target_return(
                    series, date, horizon, source_times[instrument_id]
                )
                key = f"{instrument_id}__H{horizon}"
                row[key] = value
                row[f"{key}__end_date"] = end_date
        rows.append(row)
    return pd.DataFrame(rows)


def run(
    processed_path: Path = DEFAULT_DB,
    decision_path: Path = DEFAULT_DECISION_DB,
    output_dir: Path = DEFAULT_OUTPUT,
    report_path: Path = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_shared_market_state_m1_walk_forward.md",
) -> dict:
    inputs = load_inputs(processed_path, decision_path)
    m1a_raw = build_raw_coordinate_panel(inputs)
    m1b_raw = build_m1b_raw_features(inputs)
    dates = m1a_raw["decision_date"].astype(str).to_numpy()
    if not np.array_equal(dates, m1b_raw["decision_date"].astype(str).to_numpy()):
        raise RuntimeError("M1-A and M1-B panels do not share identical ordered decision dates")
    folds = monthly_expanding_folds(dates)
    if not folds:
        raise RuntimeError("No monthly expanding folds could be constructed")

    future_targets = _build_future_targets(inputs)
    if not np.array_equal(dates, future_targets["decision_date"].astype(str).to_numpy()):
        raise RuntimeError("Future-target panel dates do not match model panel dates")
    source_anchors = _source_anchor_timestamps(inputs, dates)

    previous: dict[tuple[str, int], dict] = {}
    canonical_maps: dict[tuple[str, int], np.ndarray] = {}
    posterior_rows: list[dict] = []
    profile_train_rows: list[dict] = []
    support_rows: list[dict] = []
    fold_rows: list[dict] = []
    alignment_rows: list[dict] = []
    target_lookup = future_targets.set_index("decision_date", drop=False)

    for fold in folds:
        fitted = _fit_fold_models(fold, m1a_raw, m1b_raw)
        fold_test_dates = dates[fold.test_indices]
        fold_train_dates = dates[fold.train_indices]
        for key, current in fitted.items():
            branch, k = key
            if key not in canonical_maps:
                canonical_maps[key] = np.arange(k, dtype=int)
            elif key in previous:
                old = previous[key]
                if branch == "M1-A":
                    alignment = align_m1a_fold_centroids(
                        old["fit"], old["pca"], old["scaler"],
                        current["fit"], current["pca"], current["scaler"],
                    )
                else:
                    alignment = align_m1b_fold_centroids(
                        old["fit"], old["scaler"], current["fit"], current["scaler"]
                    )
                canonical_maps[key] = _compose_state_mapping(
                    canonical_maps[key], alignment.previous_to_current
                )
                alignment_rows.append({
                    "fold_id": fold.fold_id,
                    "branch": branch,
                    "k": k,
                    "previous_to_current": alignment.previous_to_current.tolist(),
                    "cost_matrix": alignment.cost_matrix.tolist(),
                    "matched_distances": alignment.matched_distances.tolist(),
                    "total_cost": alignment.total_cost,
                    "mean_cost": alignment.mean_cost,
                    "normalized_mean_cost": alignment.normalized_mean_cost,
                    "coordinate_dimension": alignment.coordinate_dimension,
                })

            branch_test_dates = fold_test_dates[current["test_valid"]]
            fold_target_rows = target_lookup.loc[branch_test_dates]
            canonical_to_current = canonical_maps[key]
            train_posterior = current["fit"].train_posterior[:, canonical_to_current]
            oos_posterior = current["fit"].test_posterior[:, canonical_to_current]
            diagnostics = diagnose_gmm_fold(
                train_posterior,
                oos_posterior,
                current["train_coordinates"],
                current["oos_coordinates"],
            )

            for support in diagnostics.train_state_support.to_dict("records"):
                support_rows.append({
                    "fold_id": fold.fold_id,
                    "branch": branch,
                    "k": k,
                    **support,
                })

            confidence = diagnostics.oos_confidence
            shift = diagnostics.distribution_shift
            branch_train_dates = fold_train_dates[current["train_valid"]]
            fold_train_target_rows = target_lookup.loc[branch_train_dates]
            for train_index, train_date in enumerate(branch_train_dates):
                train_target_record = fold_train_target_rows.iloc[train_index]
                train_base = {
                    "fold_id": fold.fold_id,
                    "first_oos_date": fold.test_start,
                    "decision_date": train_date,
                    "branch": branch,
                    "k": k,
                }
                for state_index in range(k):
                    train_base[f"posterior_state_{state_index}"] = float(
                        train_posterior[train_index, state_index]
                    )
                for instrument_id in TARGET_IDS:
                    train_base[f"{instrument_id}__source_anchor"] = source_anchors[instrument_id][
                        np.searchsorted(dates, train_date)
                    ]
                    for horizon in HORIZONS:
                        target_key = f"{instrument_id}__H{horizon}"
                        train_base[target_key] = train_target_record[target_key]
                        train_base[f"{target_key}__end_date"] = train_target_record[
                            f"{target_key}__end_date"
                        ]
                profile_train_rows.append(train_base)

            for row_index, decision_date in enumerate(branch_test_dates):
                target_record = fold_target_rows.iloc[row_index]
                base = {
                    "fold_id": fold.fold_id,
                    "decision_date": decision_date,
                    "decision_index": int(np.searchsorted(dates, decision_date)),
                    "branch": branch,
                    "k": k,
                    "n_train_complete": current["fit"].n_train,
                    "n_oos_complete": current["fit"].n_test,
                    "max_posterior": float(np.max(oos_posterior[row_index])),
                    "predicted_state": int(np.argmax(oos_posterior[row_index])),
                    "low_confidence": bool(
                        confidence.low_confidence_flags[row_index]
                    ) if confidence is not None else False,
                    "nearest_train_rms_distance": float(
                        shift.oos_nearest_train_distances[row_index]
                    ) if len(shift.oos_nearest_train_distances) else np.nan,
                    "out_of_domain": bool(
                        shift.oos_out_of_domain_flags[row_index]
                    ) if len(shift.oos_out_of_domain_flags) else False,
                    "period": _period_label(decision_date),
                }
                for state_index in range(k):
                    base[f"posterior_state_{state_index}"] = float(
                        oos_posterior[row_index, state_index]
                    )
                for instrument_id in TARGET_IDS:
                    for horizon in HORIZONS:
                        target_key = f"{instrument_id}__H{horizon}"
                        base[target_key] = target_record[target_key]
                        base[f"{target_key}__end_date"] = target_record[
                            f"{target_key}__end_date"
                        ]
                posterior_rows.append(base)

            fold_rows.append({
                "fold_id": fold.fold_id,
                "train_cutoff": fold.train_cutoff,
                "test_start": fold.test_start,
                "test_end": fold.test_end,
                "branch": branch,
                "k": k,
                "n_train_complete": current["fit"].n_train,
                "n_oos_complete": current["fit"].n_test,
                "train_state_support": diagnostics.train_state_support.to_dict("records"),
                "low_confidence_threshold": confidence.threshold if confidence else (
                    0.60 if k == 2 else 0.50
                ),
                "low_confidence_share": confidence.low_confidence_share if confidence else np.nan,
                "ood_train_loo_q95_threshold": shift.train_loo_distance_threshold,
                "ood_share": shift.out_of_domain_share,
                "pca_components": current["pca"].n_components if branch == "M1-A" else None,
                "pca_explained_variance": current["pca"].explained_variance_ratio if branch == "M1-A" else None,
            })
            previous[key] = current

    output_dir.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    posterior_path = output_dir / "m1_oos_posterior_and_targets.csv"
    support_path = output_dir / "m1_train_state_support.csv"
    profile_train_path = output_dir / "m1_profile_train_posterior_and_targets.csv"
    fold_path = output_dir / "m1_fold_diagnostics.json"
    alignment_path = output_dir / "m1_state_alignment.json"
    metadata_path = output_dir / "m1_walk_forward_metadata.json"

    posterior_frame = pd.DataFrame(posterior_rows)
    posterior_frame.to_csv(posterior_path, index=False)
    pd.DataFrame(support_rows).to_csv(support_path, index=False)
    pd.DataFrame(profile_train_rows).to_csv(profile_train_path, index=False)
    fold_path.write_text(json.dumps(fold_rows, indent=2, default=_jsonable), encoding="utf-8")
    alignment_path.write_text(json.dumps(alignment_rows, indent=2, default=_jsonable), encoding="utf-8")

    metadata = {
        "stage": "M1_MONTHLY_EXPANDING_WALK_FORWARD",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "decision_dates": int(len(dates)),
        "folds": int(len(folds)),
        "branches": list(BRANCHES),
        "state_counts": list(STATE_COUNTS),
        "horizons": list(HORIZONS),
        "period_support_minimum_kish_ess": 60,
        "future_target_rule": (
            "For each decision date, sum the next H source-observation changes strictly after "
            "00:05 UTC, only when all changes are finite and the predecessor plus selected "
            "observations remain in one continuity segment. No source close is reused within "
            "a single target window."
        ),
        "fit_policy": (
            "Monthly expanding folds. All scalers, PCA, GMM and OOD references are fitted "
            "inside each fold using train rows only. OOS posterior is generated without refit."
        ),
        "inference_status": "NOT_IMPLEMENTED_IN_THIS_ENGINEERING_STAGE",
        "survival_verdict_status": "NOT_COMPUTED",
        "outputs": [
            str(posterior_path), str(support_path), str(profile_train_path),
            str(fold_path), str(alignment_path), str(metadata_path),
        ],
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    report_lines = [
        "# H6 M1 — monthly expanding walk-forward artifacts",
        "",
        f"- Generated UTC: {metadata['generated_at_utc']}",
        f"- Decision dates: {len(dates):,}",
        f"- Monthly test folds: {len(folds):,}",
        "- This runner performs real-data monthly train/OOS PCA-GMM fits. It does not calculate confirmatory p-values, Holm-adjusted inference or survival verdicts.",
        "- Train posterior/target rows are saved separately for profile construction; target purge and source-close deduplication are applied by the profile builder, not by this WF artifact writer.",
        "",
        "## Fold diagnostics",
        "",
        "| Branch | K | Folds | Median train rows | Median OOS rows | Median low-confidence share | Median OOD share |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    fold_frame = pd.DataFrame(fold_rows)
    for branch in BRANCHES:
        for k in STATE_COUNTS:
            subset = fold_frame[(fold_frame.branch == branch) & (fold_frame.k == k)]
            report_lines.append(
                f"| {branch} | {k} | {len(subset)} | "
                f"{subset.n_train_complete.median():.0f} | {subset.n_oos_complete.median():.0f} | "
                f"{subset.low_confidence_share.median():.3%} | {subset.ood_share.median():.3%} |"
            )
    report_lines += [
        "",
        "## Artifact boundaries",
        "",
        "- Posterior state columns use fold-aligned canonical state identities, aligned independently within each branch and K.",
        "- Alignment diagnostics retain the full cost matrix and previous-to-current assignment for every adjacent fold.",
        "- Future target values are included only as outcome columns; they are never passed to scaler, PCA, GMM, state alignment or OOD calculations.",
        "- No M1-A versus M1-B alignment-cost comparison is made.",
        "- The separate train artifact contains posterior weights and target values; profile construction must purge target end dates at the first OOS date and deduplicate by instrument source-close anchor.",
        "- No profile aggregation, period ESS gate, confirmatory inference, Holm correction or SURVIVED/KILLED verdict is performed in this stage.",
        "",
    ]
    report_path.write_text("\n".join(report_lines), encoding="utf-8")
    return {
        "posterior_path": posterior_path,
        "support_path": support_path,
        "profile_train_path": profile_train_path,
        "fold_path": fold_path,
        "alignment_path": alignment_path,
        "metadata_path": metadata_path,
        "report_path": report_path,
        "metadata": metadata,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run H6 M1 monthly expanding PCA-GMM walk-forward; no confirmatory verdicts."
    )
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--report",
        type=Path,
        default=ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_shared_market_state_m1_walk_forward.md",
    )
    args = parser.parse_args()
    result = run(args.processed_db, args.decision_db, args.output_dir, args.report)
    print(f"M1 walk-forward complete: {result['metadata']['folds']} monthly folds")
    print(f"Posterior and target artifact: {result['posterior_path']}")
    print(f"Report: {result['report_path']}")


if __name__ == "__main__":
    main()
