from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .coordinates import build_raw_coordinate_panel
from .data import (
    DEFAULT_DB,
    DEFAULT_DECISION_DB,
    ROOT,
    PanelInputs,
    TARGET_IDS,
    load_inputs,
)
from .m1_features import build_m1b_raw_features
from .m1_models import (
    monthly_expanding_folds,
    prepare_m1a_fold,
    prepare_m1b_fold,
)


PERIODS = (
    ("pre_2020", None, "2020-01-01"),
    ("2020_2021", "2020-01-01", "2022-01-01"),
    ("2022_2023", "2022-01-01", "2024-01-01"),
    ("2024_onward", "2024-01-01", None),
)
HORIZONS = (5, 20)
BRANCHES = ("M1-A", "M1-B-K2", "M1-B-K3")


def period_name(value: str) -> str:
    date_value = pd.Timestamp(value)
    if date_value < pd.Timestamp("2020-01-01"):
        return "pre_2020"
    if date_value < pd.Timestamp("2022-01-01"):
        return "2020_2021"
    if date_value < pd.Timestamp("2024-01-01"):
        return "2022_2023"
    return "2024_onward"


def future_target_window_available(
    series,
    decision_date: str,
    horizon: int,
    source_time_ns: np.ndarray | None = None,
) -> tuple[bool, str | None]:
    """Availability only: the next H source observations after decision time must form one contiguous, finite target window."""
    if horizon not in HORIZONS:
        raise ValueError(f"Only registered target horizons are allowed: {HORIZONS}")
    decision = pd.Timestamp(f"{str(decision_date)[:10]}T00:05:00Z")

    if source_time_ns is not None:
        timestamps = np.asarray(source_time_ns, dtype=np.int64)
    elif hasattr(series, "source_times"):
        source_times = pd.DatetimeIndex(
            pd.to_datetime(series.source_times, utc=True, errors="coerce")
        ).as_unit("ns")
        if (
            source_times.isna().any()
            or not source_times.is_monotonic_increasing
            or source_times.has_duplicates
        ):
            raise ValueError("Source timestamps must be valid and strictly increasing")
        timestamps = source_times.asi8
    else:
        # Lightweight synthetic fixtures may provide dates only; production PanelInputs always have source_times.
        date_values = np.asarray(series.dates, dtype="datetime64[ns]")
        decision_day = np.datetime64(str(decision_date)[:10], "ns")
        start = int(np.searchsorted(date_values, decision_day, side="right"))
        stop = start + horizon
        if start <= 0 or stop > len(date_values):
            return False, None
        selected_indices = np.arange(start, stop, dtype=int)
        timestamps = None

    if timestamps is not None:
        if timestamps.ndim != 1 or len(timestamps) != len(series.dates):
            raise ValueError("Source timestamps must align one-to-one with series observations")
        if np.any(np.diff(timestamps) <= 0):
            raise ValueError("Source timestamps must be strictly increasing")
        start = int(np.searchsorted(timestamps, decision.value, side="right"))
        stop = start + horizon
        if start <= 0 or stop > len(series.dates):
            return False, None
        selected_indices = np.arange(start, stop, dtype=int)

    # Every selected return must exist, and selected rows plus the predecessor
    # must stay in one continuity segment because each change is an adjacent-row return.
    changes = np.asarray(series.changes, dtype=float)[selected_indices]
    segments = np.asarray(series.segments)[selected_indices[0] - 1:selected_indices[-1] + 1]
    if len(changes) != horizon or len(segments) != horizon + 1:
        return False, None
    if not np.isfinite(changes).all():
        return False, None
    if not np.all(segments == segments[0]):
        return False, None
    return True, str(series.dates[selected_indices[-1]])


def build_target_availability_panel(inputs: PanelInputs) -> pd.DataFrame:
    """Build boolean future-label availability; realized target values are never read."""
    source_time_ns: dict[str, np.ndarray] = {}
    for instrument_id in TARGET_IDS:
        series = inputs.series[instrument_id]
        source_times = pd.DatetimeIndex(
            pd.to_datetime(series.source_times, utc=True, errors="coerce")
        ).as_unit("ns")
        if (
            source_times.isna().any()
            or not source_times.is_monotonic_increasing
            or source_times.has_duplicates
        ):
            raise ValueError(f"Invalid source timestamp sequence for {instrument_id}")
        source_time_ns[instrument_id] = source_times.asi8

    rows: list[dict] = []
    for raw_date in inputs.decision_dates:
        decision_date = str(raw_date)
        row: dict[str, object] = {"decision_date": decision_date}
        for instrument_id in TARGET_IDS:
            series = inputs.series[instrument_id]
            for horizon in HORIZONS:
                available, end_date = future_target_window_available(
                    series, decision_date, horizon, source_time_ns[instrument_id]
                )
                key = f"{instrument_id}__H{horizon}"
                row[key] = bool(available)
                row[f"{key}__end_date"] = end_date
        rows.append(row)
    return pd.DataFrame(rows)


def walk_forward_input_eligibility(
    m1a_raw: pd.DataFrame,
    m1b_raw: pd.DataFrame,
) -> dict[str, np.ndarray]:
    """Count complete test-fold inputs using train-only scalers, without fitting models."""
    if not m1a_raw["decision_date"].equals(m1b_raw["decision_date"]):
        raise ValueError("M1-A and M1-B raw panels must have identical ordered decision dates")
    dates = m1a_raw["decision_date"].astype(str).to_numpy()
    eligibility = {
        branch: np.zeros(len(dates), dtype=bool) for branch in BRANCHES
    }

    for fold in monthly_expanding_folds(dates):
        train_a, _, _, test_a_valid, _ = prepare_m1a_fold(
            m1a_raw.iloc[fold.train_indices],
            m1a_raw.iloc[fold.test_indices],
        )
        # M1-A PCA requires at least eight complete train rows; this also exceeds K=3.
        if len(train_a) >= 8:
            eligibility["M1-A"][fold.test_indices] = test_a_valid

        train_b, _, _, test_b_valid, _ = prepare_m1b_fold(
            m1b_raw.iloc[fold.train_indices],
            m1b_raw.iloc[fold.test_indices],
        )
        # GMM requires strictly more train observations than K.
        if len(train_b) > 2:
            eligibility["M1-B-K2"][fold.test_indices] = test_b_valid
        if len(train_b) > 3:
            eligibility["M1-B-K3"][fold.test_indices] = test_b_valid

    return eligibility


def build_period_availability_tables(
    decision_dates: np.ndarray,
    eligibility: dict[str, np.ndarray],
    target_availability: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    dates = pd.Series(pd.to_datetime(decision_dates, errors="raise"))
    n_dates = len(dates)
    expected_dates = dates.dt.strftime("%Y-%m-%d").to_list()
    if target_availability["decision_date"].astype(str).to_list() != expected_dates:
        raise ValueError("Target availability dates must match decision dates exactly and in order")
    for branch in BRANCHES:
        if branch not in eligibility:
            raise ValueError(f"Missing eligibility vector for {branch}")
        if np.asarray(eligibility[branch]).shape != (n_dates,):
            raise ValueError(f"Eligibility vector for {branch} has the wrong length")

    labels = dates.map(lambda value: period_name(value.strftime("%Y-%m-%d"))).to_numpy()
    model_rows: list[dict] = []
    profile_rows: list[dict] = []
    for period, _, _ in PERIODS:
        period_mask = labels == period
        period_count = int(period_mask.sum())
        for branch in BRANCHES:
            branch_eligible = np.asarray(eligibility[branch], dtype=bool)
            eligible_count = int(np.sum(period_mask & branch_eligible))
            model_rows.append({
                "period": period,
                "branch": branch,
                "decision_dates": period_count,
                "eligible_model_input_dates": eligible_count,
                "eligible_model_input_share": (
                    float(eligible_count / period_count) if period_count else float("nan")
                ),
            })
            for instrument_id in TARGET_IDS:
                for horizon in HORIZONS:
                    target_key = f"{instrument_id}__H{horizon}"
                    target_mask = target_availability[target_key].to_numpy(dtype=bool)
                    target_count = int(np.sum(period_mask & target_mask))
                    joint_count = int(np.sum(period_mask & branch_eligible & target_mask))
                    profile_rows.append({
                        "period": period,
                        "branch": branch,
                        "instrument_id": instrument_id,
                        "horizon": horizon,
                        "decision_dates": period_count,
                        "eligible_model_input_dates": eligible_count,
                        "target_available_dates": target_count,
                        "potential_profile_observations": joint_count,
                        "potential_profile_share": (
                            float(joint_count / period_count) if period_count else float("nan")
                        ),
                    })
    return pd.DataFrame(model_rows), pd.DataFrame(profile_rows)


def run(
    processed_path: Path = DEFAULT_DB,
    decision_path: Path = DEFAULT_DECISION_DB,
    output_dir: Path = ROOT / "data" / "gm_dataset" / "h6_shared_state" / "m1_period_availability",
    report_path: Path = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_shared_market_state_m1_availability.md",
) -> dict:
    inputs = load_inputs(processed_path, decision_path)
    m1a_raw = build_raw_coordinate_panel(inputs)
    m1b_raw = build_m1b_raw_features(inputs)
    eligibility = walk_forward_input_eligibility(m1a_raw, m1b_raw)
    target_availability = build_target_availability_panel(inputs)
    model_table, profile_table = build_period_availability_tables(
        m1a_raw["decision_date"].astype(str).to_numpy(),
        eligibility,
        target_availability,
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    model_path = output_dir / "period_model_input_availability.csv"
    profile_path = output_dir / "period_profile_observation_availability.csv"
    target_path = output_dir / "future_target_availability.csv"
    metadata_path = output_dir / "availability_audit_metadata.json"
    model_table.to_csv(model_path, index=False)
    profile_table.to_csv(profile_path, index=False)
    target_availability.to_csv(target_path, index=False)

    metadata = {
        "stage": "M1_NON_OOS_PERIOD_AVAILABILITY_AUDIT",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "decision_dates": int(len(m1a_raw)),
        "periods": [item[0] for item in PERIODS],
        "branches": list(BRANCHES),
        "horizons": list(HORIZONS),
        "target_availability_rule": (
            "For each decision date, the next H source observations strictly after the 00:05 UTC decision timestamp must have finite changes and remain "
            "inside one continuity segment. Only availability booleans and target end dates "
            "are used; realized future return values are not calculated or inspected."
        ),
        "fold_eligibility_rule": (
            "Monthly expanding folds; train-only branch scaler; M1-A requires at least 8 "
            "complete train rows; M1-B K2/K3 require more train rows than K. No PCA or GMM "
            "is fitted and no OOS model result is produced."
        ),
        "profile_counts_are": (
            "Potential eligible OOS observations before posterior weighting, state-specific "
            "support, profile inference and any owner-approved period minimum."
        ),
        "machine_outputs": [
            str(model_path), str(profile_path), str(target_path), str(metadata_path)
        ],
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    lines = [
        "# H6 M1 — non-OOS period availability audit",
        "",
        f"- Generated UTC: {metadata['generated_at_utc']}",
        f"- Decision dates: {len(m1a_raw):,}",
        "- No PCA/GMM fitting, OOS model evaluation or realized target-return calculation was performed.",
        "- Counts are potential profile observations before posterior weighting and state-specific support.",
        "",
        "## Model-input availability",
        "",
        "| Period | Branch | Decision dates | Eligible input dates | Eligible share |",
        "|---|---|---:|---:|---:|",
    ]
    for row in model_table.itertuples(index=False):
        lines.append(
            f"| {row.period} | {row.branch} | {row.decision_dates:,} | "
            f"{row.eligible_model_input_dates:,} | {row.eligible_model_input_share:.3%} |"
        )
    lines += [
        "",
        "## Profile candidate availability",
        "",
        "Detailed instrument × horizon counts are in period_profile_observation_availability.csv.",
        "The table reports the intersection of eligible model-input dates and continuity-safe future-target availability.",
        "These counts are upper bounds before posterior weights, state-specific ESS, profile uncertainty and the final local support gates.",
        "",
        "## Interpretation boundary",
        "",
        "This is a non-OOS availability audit. It does not choose period support minima, evaluate state quality, inspect realized future returns, fit PCA/GMM, or create a survival verdict. Period minima must be selected from these availability counts before OOS profile results are reviewed.",
        "",
    ]
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return {
        "model_availability_path": model_path,
        "profile_availability_path": profile_path,
        "target_availability_path": target_path,
        "metadata_path": metadata_path,
        "report_path": report_path,
        "metadata": metadata,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit non-OOS M1 period availability without fitting PCA/GMM"
    )
    parser.add_argument("--processed-db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--decision-db", type=Path, default=DEFAULT_DECISION_DB)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "data" / "gm_dataset" / "h6_shared_state" / "m1_period_availability",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_shared_market_state_m1_availability.md",
    )
    args = parser.parse_args()
    result = run(args.processed_db, args.decision_db, args.output_dir, args.report)
    print(f"M1 availability audit complete: {result['metadata']['decision_dates']} dates")
    print(f"Model availability: {result['model_availability_path']}")
    print(f"Profile availability: {result['profile_availability_path']}")
    print(f"Report: {result['report_path']}")


if __name__ == "__main__":
    main()
