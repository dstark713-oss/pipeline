from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .data import ROOT


PERIOD_ORDER = ("pre_2020", "2020_2021", "2022_2023", "2024_onward")
BRANCH_ORDER = ("M1-A", "M1-B-K2", "M1-B-K3")
HORIZON_ORDER = (5, 20)
EXPECTED_INSTRUMENTS = 10
EXPECTED_ROWS = len(PERIOD_ORDER) * len(BRANCH_ORDER) * EXPECTED_INSTRUMENTS * len(HORIZON_ORDER)
REQUIRED_COLUMNS = {
    "period",
    "branch",
    "instrument_id",
    "horizon",
    "decision_dates",
    "eligible_model_input_dates",
    "target_available_dates",
    "potential_profile_observations",
    "potential_profile_share",
}


def load_profile_availability(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(frame.columns)
    if missing:
        raise ValueError(f"Profile availability CSV is missing columns: {sorted(missing)}")

    frame = frame.copy()
    frame["period"] = frame["period"].astype(str)
    frame["branch"] = frame["branch"].astype(str)
    frame["instrument_id"] = frame["instrument_id"].astype(str)
    frame["horizon"] = pd.to_numeric(frame["horizon"], errors="raise").astype(int)

    numeric = (
        "decision_dates",
        "eligible_model_input_dates",
        "target_available_dates",
        "potential_profile_observations",
    )
    for column in numeric:
        frame[column] = pd.to_numeric(frame[column], errors="raise")
        if frame[column].isna().any() or (frame[column] < 0).any():
            raise ValueError(f"{column} must contain non-negative numeric values")
        if not np.all(np.equal(frame[column], np.floor(frame[column]))):
            raise ValueError(f"{column} must contain integer counts")

    if not set(frame["period"]).issubset(PERIOD_ORDER):
        raise ValueError("CSV contains an unregistered period")
    if not set(frame["branch"]).issubset(BRANCH_ORDER):
        raise ValueError("CSV contains an unregistered branch")
    if not set(frame["horizon"]).issubset(HORIZON_ORDER):
        raise ValueError("CSV contains an unregistered horizon")
    if frame.duplicated(["period", "branch", "instrument_id", "horizon"]).any():
        raise ValueError("CSV contains duplicate period/branch/instrument/horizon rows")

    if len(frame) != EXPECTED_ROWS:
        raise ValueError(
            f"Expected {EXPECTED_ROWS} rows (4 periods × 3 branches × 10 instruments × 2 horizons), "
            f"found {len(frame)}"
        )

    expected_keys = {
        (period, branch, instrument, horizon)
        for period in PERIOD_ORDER
        for branch in BRANCH_ORDER
        for instrument in sorted(frame["instrument_id"].unique())
        for horizon in HORIZON_ORDER
    }
    actual_keys = set(
        frame[["period", "branch", "instrument_id", "horizon"]]
        .itertuples(index=False, name=None)
    )
    if actual_keys != expected_keys:
        missing_keys = sorted(expected_keys - actual_keys)
        extra_keys = sorted(actual_keys - expected_keys)
        raise ValueError(f"CSV key grid is incomplete; missing={missing_keys[:8]}, extra={extra_keys[:8]}")

    if frame["instrument_id"].nunique() != EXPECTED_INSTRUMENTS:
        raise ValueError(
            f"Expected {EXPECTED_INSTRUMENTS} instruments, found {frame['instrument_id'].nunique()}"
        )
    if (frame["potential_profile_observations"] > frame["eligible_model_input_dates"]).any():
        raise ValueError("Potential profile observations cannot exceed eligible model-input dates")
    if (frame["potential_profile_observations"] > frame["target_available_dates"]).any():
        raise ValueError("Potential profile observations cannot exceed target-available dates")
    if (frame["eligible_model_input_dates"] > frame["decision_dates"]).any():
        raise ValueError("Eligible model-input dates cannot exceed decision dates")
    if (frame["target_available_dates"] > frame["decision_dates"]).any():
        raise ValueError("Target-available dates cannot exceed decision dates")

    expected_share = frame["potential_profile_observations"] / frame["decision_dates"].replace(0, np.nan)
    supplied_share = pd.to_numeric(frame["potential_profile_share"], errors="coerce")
    valid = frame["decision_dates"] > 0
    if supplied_share[valid].isna().any() or not np.allclose(
        supplied_share[valid], expected_share[valid], atol=0.00051, rtol=0
    ):
        raise ValueError("potential_profile_share does not match potential observations / decision dates")

    return frame


def _fmt(value: float) -> str:
    if pd.isna(value):
        return "n/a"
    return f"{value:,.1f}" if not float(value).is_integer() else f"{int(value):,}"


def _pct(numerator: float, denominator: float) -> str:
    return "n/a" if denominator == 0 else f"{100.0 * numerator / denominator:.1f}%"


def build_report(frame: pd.DataFrame, source_path: Path) -> str:
    lines = [
        "# H6 M1 — detailed non-OOS period availability review",
        "",
        f"- Source: `{source_path.as_posix()}`",
        f"- Rows validated: {len(frame)} / {EXPECTED_ROWS}",
        "- Scope: availability only; no PCA/GMM fitting, posterior evaluation, realized-return calculation or survival verdict.",
        "- Counts are upper bounds before posterior weighting, state-specific ESS, profile uncertainty and support gates.",
        "",
        "## 1. Period × branch summary",
        "",
        "| Period | Branch | Decision dates | Eligible model dates | Eligible share | Median profile candidates | Min | Max | Zero cells | Cells below 60 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for period in PERIOD_ORDER:
        for branch in BRANCH_ORDER:
            subset = frame[(frame.period == period) & (frame.branch == branch)]
            counts = subset["potential_profile_observations"].to_numpy(dtype=float)
            eligible = int(subset["eligible_model_input_dates"].iloc[0])
            decision_dates = int(subset["decision_dates"].iloc[0])
            eligible_share = _pct(eligible, decision_dates)
            lines.append(
                f"| {period} | {branch} | {decision_dates:,} | {eligible:,} | {eligible_share} | "
                f"{_fmt(float(np.median(counts)))} | {int(np.min(counts)):,} | {int(np.max(counts)):,} | "
                f"{int(np.sum(counts == 0))} | {int(np.sum(counts < 60))} |"
            )

    lines += [
        "",
        "Interpretation: eligible share is eligible model-input dates divided by all decision dates in that period. The 60-observation column is a descriptive reference against the already-approved state-level ESS threshold, not a proposed period minimum. Raw candidate counts are not state-specific ESS.",
        "",
        "## 2. Instrument × horizon bottlenecks",
        "",
        "Each cell below is the potential profile observation count. These are not weighted support or effective sample sizes.",
        "",
    ]

    for period in PERIOD_ORDER:
        lines += [
            f"### {period}",
            "",
            "| Instrument | Horizon | M1-A | M1-B-K2 | M1-B-K3 | Lowest branch |",
            "|---|---:|---:|---:|---:|---|",
        ]
        for instrument in sorted(frame["instrument_id"].unique()):
            for horizon in HORIZON_ORDER:
                cell = frame[
                    (frame.period == period)
                    & (frame.instrument_id == instrument)
                    & (frame.horizon == horizon)
                ]
                by_branch = {
                    row.branch: int(row.potential_profile_observations)
                    for row in cell.itertuples(index=False)
                }
                lowest = min(by_branch, key=by_branch.get)
                lines.append(
                    f"| {instrument} | H{horizon} | {by_branch['M1-A']:,} | "
                    f"{by_branch['M1-B-K2']:,} | {by_branch['M1-B-K3']:,} | {lowest} |"
                )
        lines.append("")

    lines += [
        "## 3. Horizon attrition",
        "",
        "For each period and branch, this compares H20 candidate availability with H5 for the same instrument. It is a coverage comparison, not a comparison of realized returns.",
        "",
        "| Period | Branch | Median H5 | Median H20 | Median H20/H5 | Instruments where H20 < H5 |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for period in PERIOD_ORDER:
        for branch in BRANCH_ORDER:
            subset = frame[(frame.period == period) & (frame.branch == branch)]
            wide = subset.pivot(index="instrument_id", columns="horizon", values="potential_profile_observations")
            ratios = wide[20] / wide[5].replace(0, np.nan)
            lines.append(
                f"| {period} | {branch} | {int(wide[5].median()):,} | {int(wide[20].median()):,} | "
                f"{_pct(float(ratios.median()), 1.0) if ratios.notna().any() else 'n/a'} | "
                f"{int((wide[20] < wide[5]).sum())} / {len(wide)} |"
            )

    lines += [
        "",
        "## 4. Branch comparison",
        "",
        "Difference is M1-B candidate count minus M1-A for the same period/instrument/horizon. Positive values mean more available candidate dates, not a better model.",
        "",
        "| Period | Comparison | Median difference | B has more | Equal | B has fewer |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for period in PERIOD_ORDER:
        pivot = frame[frame.period == period].pivot(
            index=["instrument_id", "horizon"], columns="branch", values="potential_profile_observations"
        )
        for branch in ("M1-B-K2", "M1-B-K3"):
            delta = pivot[branch] - pivot["M1-A"]
            lines.append(
                f"| {period} | {branch} − M1-A | {_fmt(float(delta.median()))} | "
                f"{int((delta > 0).sum())} | {int((delta == 0).sum())} | {int((delta < 0).sum())} |"
            )

    lines += [
        "",
        "## 5. Decision-useful observations",
        "",
    ]
    for period in PERIOD_ORDER:
        period_frame = frame[frame.period == period]
        total_candidates = int(period_frame.drop_duplicates(
            ["branch", "instrument_id", "horizon"]
        )["potential_profile_observations"].sum())
        weakest = (
            period_frame.groupby(["instrument_id", "horizon"])["potential_profile_observations"]
            .median()
            .sort_values()
            .head(3)
        )
        strongest = (
            period_frame.groupby(["instrument_id", "horizon"])["potential_profile_observations"]
            .median()
            .sort_values(ascending=False)
            .head(3)
        )
        lines.append(f"### {period}")
        lines.append(f"- Sum across branch/instrument/horizon cells (overlapping dates; not a unique-observation total): {total_candidates:,}.")
        lines.append("- Lowest median-availability instrument/horizon pairs across branches:")
        for (instrument, horizon), value in weakest.items():
            lines.append(f"  - {instrument} H{horizon}: median {_fmt(float(value))}.")
        lines.append("- Highest median-availability instrument/horizon pairs across branches:")
        for (instrument, horizon), value in strongest.items():
            lines.append(f"  - {instrument} H{horizon}: median {_fmt(float(value))}.")
        lines.append("")

    lines += [
        "## 6. What this audit does not decide",
        "",
        "- It does not convert raw candidate observations into state-specific Kish ESS.",
        "- It does not set period support minima automatically. A period minimum must be feasible for the weaker instrument/horizon profiles and must preserve the already-approved requirement that a profile be supported in at least two periods, with 2024 onward evaluated separately.",
        "- It does not change the existing local profile stability rules or the Holm inference family.",
        "- It does not rank M1-A versus M1-B on model quality. Availability is a data-coverage property only.",
        "- No OOS posterior, state labels, conditional return profiles or survival verdicts are inspected or produced.",
        "",
    ]
    return "\n".join(lines)


def run(
    input_path: Path = ROOT / "data" / "gm_dataset" / "h6_shared_state" / "m1_period_availability" / "period_profile_observation_availability.csv",
    report_path: Path = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_shared_market_state_m1_period_availability_review.md",
) -> Path:
    frame = load_profile_availability(input_path)
    report = build_report(frame, input_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    return report_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Read the non-OOS M1 profile-availability CSV and write a reviewable Markdown report."
    )
    parser.add_argument("--input", type=Path, default=ROOT / "data" / "gm_dataset" / "h6_shared_state" / "m1_period_availability" / "period_profile_observation_availability.csv")
    parser.add_argument("--report", type=Path, default=ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_shared_market_state_m1_period_availability_review.md")
    args = parser.parse_args()
    output = run(args.input, args.report)
    print(f"M1 period availability review written: {output}")


if __name__ == "__main__":
    main()
