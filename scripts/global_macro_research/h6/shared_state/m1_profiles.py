from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .data import ROOT, TARGET_IDS
from .m1_diagnostics import kish_effective_sample_size
from .m1_walk_forward import HORIZONS, _period_label, select_profile_training_observations

POSTERIOR_PREFIX = "posterior_state_"
PERIOD_ESS_MINIMUM = 60.0


def _weighted_quantile(values: np.ndarray, weights: np.ndarray, quantile: float) -> float:
    x = np.asarray(values, dtype=float)
    w = np.asarray(weights, dtype=float)
    if x.ndim != 1 or w.ndim != 1 or len(x) != len(w):
        raise ValueError("values and weights must be matching one-dimensional arrays")
    if not 0.0 <= quantile <= 1.0:
        raise ValueError("quantile must be in [0, 1]")
    valid = np.isfinite(x) & np.isfinite(w) & (w > 0.0)
    x, w = x[valid], w[valid]
    if not len(x):
        return float("nan")
    order = np.argsort(x, kind="mergesort")
    x, w = x[order], w[order]
    cutoff = quantile * float(np.sum(w))
    index = min(int(np.searchsorted(np.cumsum(w), cutoff, side="left")), len(x) - 1)
    return float(x[index])


def _weighted_summary(values: np.ndarray, weights: np.ndarray) -> dict:
    x = np.asarray(values, dtype=float)
    w = np.asarray(weights, dtype=float)
    valid = np.isfinite(x) & np.isfinite(w) & (w > 0.0)
    x, w = x[valid], w[valid]
    if not len(x):
        return {
            "n_observations": 0,
            "posterior_weight_sum": 0.0,
            "kish_ess": 0.0,
            "weighted_mean": float("nan"),
            "weighted_median": float("nan"),
            "weighted_q25": float("nan"),
            "weighted_q75": float("nan"),
            "weighted_variance": float("nan"),
        }
    total = float(np.sum(w))
    mean = float(np.dot(x, w) / total)
    variance = float(np.dot((x - mean) ** 2, w) / total)
    return {
        "n_observations": int(len(x)),
        "posterior_weight_sum": total,
        "kish_ess": kish_effective_sample_size(w),
        "weighted_mean": mean,
        "weighted_median": _weighted_quantile(x, w, 0.50),
        "weighted_q25": _weighted_quantile(x, w, 0.25),
        "weighted_q75": _weighted_quantile(x, w, 0.75),
        "weighted_variance": variance,
    }


def _posterior_columns(frame: pd.DataFrame, k: int) -> list[str]:
    columns = [f"{POSTERIOR_PREFIX}{state}" for state in range(k)]
    missing = set(columns).difference(frame.columns)
    if missing:
        raise ValueError(f"Missing posterior columns: {sorted(missing)}")
    return columns


def build_purged_train_profiles(
    train_frame: pd.DataFrame,
    support_frame: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build historical profiles using only train targets completed before each OOS fold."""
    required = {"fold_id", "first_oos_date", "branch", "k", "decision_date"}
    if not required.issubset(train_frame.columns):
        raise ValueError(f"Training artifact missing columns: {sorted(required - set(train_frame.columns))}")
    profile_rows: list[dict] = []
    period_rows: list[dict] = []

    for (fold_id, branch, k), group in train_frame.groupby(
        ["fold_id", "branch", "k"], sort=True
    ):
        k = int(k)
        first_oos_date = str(group["first_oos_date"].iloc[0])
        columns = _posterior_columns(group, k)
        support = support_frame[
            (support_frame["fold_id"] == fold_id)
            & (support_frame["branch"] == branch)
            & (support_frame["k"] == k)
        ].set_index("state_id")

        for instrument_id in TARGET_IDS:
            for horizon in HORIZONS:
                selected = select_profile_training_observations(
                    group, instrument_id, horizon, first_oos_date
                )
                target_key = f"{instrument_id}__H{horizon}"
                if len(selected):
                    unconditional_mean = float(selected[target_key].mean())
                else:
                    unconditional_mean = float("nan")

                for state in range(k):
                    weights = selected[f"{POSTERIOR_PREFIX}{state}"].to_numpy(dtype=float)
                    values = selected[target_key].to_numpy(dtype=float)
                    summary = _weighted_summary(values, weights)
                    state_status = (
                        str(support.loc[state, "state_status"])
                        if state in support.index else "MISSING_TRAIN_SUPPORT"
                    )
                    profile_rows.append({
                        "fold_id": fold_id,
                        "first_oos_date": first_oos_date,
                        "branch": branch,
                        "k": k,
                        "instrument_id": instrument_id,
                        "horizon": horizon,
                        "state_id": state,
                        "state_status": state_status,
                        "unconditional_train_mean": unconditional_mean,
                        "weighted_mean_excess_vs_unconditional": (
                            summary["weighted_mean"] - unconditional_mean
                            if np.isfinite(summary["weighted_mean"]) and np.isfinite(unconditional_mean)
                            else float("nan")
                        ),
                        "profile_status": (
                            "UNSUPPORTED_STATE" if state_status == "UNSUPPORTED_STATE"
                            else "PROFILE_COMPUTED" if summary["n_observations"] > 0
                            else "NO_PURGED_TARGETS"
                        ),
                        **summary,
                    })

                    if len(selected):
                        period_labels = selected["decision_date"].map(
                            lambda value: _period_label(str(value)[:10])
                        )
                        for period, period_group in selected.assign(
                            _profile_period=period_labels
                        ).groupby("_profile_period", sort=True):
                            period_summary = _weighted_summary(
                                period_group[target_key].to_numpy(dtype=float),
                                period_group[f"{POSTERIOR_PREFIX}{state}"].to_numpy(dtype=float),
                            )
                            period_rows.append({
                                "fold_id": fold_id,
                                "first_oos_date": first_oos_date,
                                "branch": branch,
                                "k": k,
                                "instrument_id": instrument_id,
                                "horizon": horizon,
                                "state_id": state,
                                "period": period,
                                "support_basis": "TRAIN_POSTERIOR_DESCRIPTIVE_ONLY",
                                **period_summary,
                            })

    return pd.DataFrame(profile_rows), pd.DataFrame(period_rows)


def build_oos_period_profiles(oos_frame: pd.DataFrame) -> pd.DataFrame:
    """Summarize realized OOS outcomes; period ESS uses OOS posterior weights only."""
    required = {"fold_id", "decision_date", "branch", "k", "period"}
    if not required.issubset(oos_frame.columns):
        raise ValueError(f"OOS artifact missing columns: {sorted(required - set(oos_frame.columns))}")
    rows: list[dict] = []
    for (branch, k, instrument_id, horizon), group in (
        oos_frame.groupby(
            ["branch", "k"], sort=True
        )
    ):
        k = int(k)
        posterior_columns = _posterior_columns(group, k)
        for instrument_id in TARGET_IDS:
            for horizon in HORIZONS:
                target_key = f"{instrument_id}__H{horizon}"
                end_key = f"{target_key}__end_date"
                if target_key not in group or end_key not in group:
                    raise ValueError(f"OOS artifact missing target columns for {target_key}")
                available = group[
                    pd.to_numeric(group[target_key], errors="coerce").notna()
                    & group[end_key].notna()
                ].copy()
                for period, period_group in available.groupby("period", sort=True):
                    for state in range(k):
                        summary = _weighted_summary(
                            period_group[target_key].to_numpy(dtype=float),
                            period_group[f"{POSTERIOR_PREFIX}{state}"].to_numpy(dtype=float),
                        )
                        rows.append({
                            "branch": branch,
                            "k": k,
                            "instrument_id": instrument_id,
                            "horizon": horizon,
                            "state_id": state,
                            "period": period,
                            "support_basis": "OOS_POSTERIOR_WEIGHTS",
                            "period_ess_minimum": PERIOD_ESS_MINIMUM,
                            "period_support_pass": bool(
                                summary["kish_ess"] >= PERIOD_ESS_MINIMUM
                            ),
                            **summary,
                        })
    return pd.DataFrame(rows)


def run(
    output_dir: Path = ROOT / "data" / "gm_dataset" / "h6_shared_state" / "m1_walk_forward",
    report_path: Path = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_shared_market_state_m1_profiles.md",
) -> dict:
    train_path = output_dir / "m1_profile_train_posterior_and_targets.csv"
    support_path = output_dir / "m1_train_state_support.csv"
    oos_path = output_dir / "m1_oos_posterior_and_targets.csv"
    train_frame = pd.read_csv(train_path)
    support_frame = pd.read_csv(support_path)
    oos_frame = pd.read_csv(oos_path)

    train_profiles, train_periods = build_purged_train_profiles(
        train_frame, support_frame
    )
    oos_periods = build_oos_period_profiles(oos_frame)
    output_dir.mkdir(parents=True, exist_ok=True)
    train_profile_path = output_dir / "m1_purged_train_profiles.csv"
    train_period_path = output_dir / "m1_train_profile_period_descriptives.csv"
    oos_period_path = output_dir / "m1_oos_period_profile_support.csv"
    train_profiles.to_csv(train_profile_path, index=False)
    train_periods.to_csv(train_period_path, index=False)
    oos_periods.to_csv(oos_period_path, index=False)

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        "\n".join([
            "# H6 M1 — conditional profile artifacts",
            "",
            f"- Purged train profiles: {len(train_profiles):,}",
            f"- Train descriptive period rows: {len(train_periods):,}",
            f"- OOS period support rows: {len(oos_periods):,}",
            "- Train profiles use posterior weights from the fold fit and only targets whose end date is strictly before the first OOS decision date.",
            "- Training profile inputs are deduplicated by instrument-specific source-close anchor, retaining the latest decision snapshot for a repeated anchor.",
            "- OOS period ESS is computed from OOS posterior weights on observations with an available realized target in that period. It is not replaced by train posterior ESS or raw row count.",
            "- Period support passes at Kish ESS >= 60. These rows are descriptive support diagnostics, not confirmatory inference or a local survival verdict.",
            "- No HAC joint tests, Holm adjustment, period direction-consistency gate, 2024 degradation test or family SURVIVED/KILLED verdict is calculated here.",
            "- Weighted quantiles use the inverse weighted empirical CDF. Uncertainty intervals are deferred to the registered HAC inference layer; no iid standard errors are substituted for overlapping-horizon returns.",
            "",
            "## OOS period support by branch",
            "",
            "| Branch | K | Period cells | ESS pass |",
            "|---|---:|---:|---:|",
            *[
                f"| {branch} | {k} | {len(subset)} | {int(subset.period_support_pass.sum())} |"
                for (branch, k), subset in oos_periods.groupby(["branch", "k"], sort=True)
            ],
            "",
        ]),
        encoding="utf-8",
    )
    return {
        "train_profiles": train_profile_path,
        "train_periods": train_period_path,
        "oos_periods": oos_period_path,
        "report": report_path,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build purged M1 train profiles and OOS period support summaries."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "data" / "gm_dataset" / "h6_shared_state" / "m1_walk_forward",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_shared_market_state_m1_profiles.md",
    )
    args = parser.parse_args()
    result = run(args.output_dir, args.report)
    print(f"Purged train profiles: {result['train_profiles']}")
    print(f"OOS period support: {result['oos_periods']}")
    print(f"Report: {result['report']}")


if __name__ == "__main__":
    main()
