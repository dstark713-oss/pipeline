from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


OOS_FOLDS = ("wf1", "wf2", "wf3", "wf4", "final_lockbox")


def _status_rank(status: str) -> int:
    return {"HEALTHY": 0, "DEGRADED": 1, "STALE": 1, "UNAVAILABLE": 1, "INCOMPLETE": 1, "BLOCKED": 2}.get(status, 1)


def _merge_status(*statuses: str) -> str:
    return max(statuses, key=_status_rank) if statuses else "UNAVAILABLE"


def _overall_status(rs_status: str, ridge_status: str) -> str:
    statuses = (rs_status, ridge_status)
    if all(status == "BLOCKED" for status in statuses):
        return "BLOCKED"
    if any(status in {"BLOCKED", "DEGRADED", "UNAVAILABLE"} for status in statuses):
        return "DEGRADED"
    return "HEALTHY"


def _historical_oos_monitor(metrics_path: Path, as_of_date: pd.Timestamp) -> dict:
    if not metrics_path.exists():
        return {
            "status": "UNAVAILABLE",
            "evidence_status": "INCOMPLETE",
            "reason": "Stage 4 daily OOS metrics artifact is absent; historical performance monitor cannot run.",
        }
    daily = pd.read_parquet(metrics_path)
    required = {
        "fold_id", "horizon", "target", "algorithm", "feature_spec",
        "formation_date", "top10_lift_over_cohort",
    }
    missing = required - set(daily.columns)
    if missing:
        return {
            "status": "UNAVAILABLE",
            "evidence_status": "INCOMPLETE",
            "reason": f"Stage 4 metrics missing columns: {sorted(missing)}",
        }

    daily = daily.copy()
    daily["formation_date"] = pd.to_datetime(daily["formation_date"], errors="coerce")
    daily = daily.loc[
        daily["fold_id"].isin(OOS_FOLDS)
        & daily["horizon"].eq(20)
        & daily["target"].eq("B")
    ]
    scope = daily.loc[
        (
            daily["algorithm"].eq("ridge")
            & daily["feature_spec"].eq("combined_all")
        )
        | (
            daily["algorithm"].eq("external_reference")
            & daily["feature_spec"].eq("frozen_rs_240_60")
        )
    ].copy()

    key = ["fold_id", "formation_date"]
    duplicates = scope.duplicated(key + ["algorithm", "feature_spec"], keep=False)
    if duplicates.any():
        return {
            "status": "UNAVAILABLE",
            "evidence_status": "INCOMPLETE",
            "duplicate_rows": int(duplicates.sum()),
            "reason": "Duplicate fold/date/model rows found in Stage 4 metrics; paired OOS coverage is ambiguous.",
        }

    ridge = scope.loc[
        scope["algorithm"].eq("ridge") & scope["feature_spec"].eq("combined_all"),
        key + ["top10_lift_over_cohort"],
    ].rename(columns={"top10_lift_over_cohort": "ridge_lift"})
    rs = scope.loc[
        scope["algorithm"].eq("external_reference")
        & scope["feature_spec"].eq("frozen_rs_240_60"),
        key + ["top10_lift_over_cohort"],
    ].rename(columns={"top10_lift_over_cohort": "rs_lift"})
    paired = ridge.merge(rs, on=key, how="inner", validate="one_to_one")
    paired = paired.replace([np.inf, -np.inf], np.nan).dropna(
        subset=["formation_date", "ridge_lift", "rs_lift"]
    ).sort_values(["formation_date", "fold_id"])
    if paired.empty:
        return {
            "status": "UNAVAILABLE",
            "evidence_status": "INCOMPLETE",
            "reason": "No paired Target B / H20 / Ridge vs RS OOS dates found.",
        }
    if paired["formation_date"].duplicated(keep=False).any():
        return {
            "status": "UNAVAILABLE",
            "evidence_status": "INCOMPLETE",
            "reason": "The same formation date appears in multiple OOS folds; fold boundaries are not disjoint.",
        }

    fold_coverage = {
        fold: int(paired["fold_id"].eq(fold).sum())
        for fold in OOS_FOLDS
    }
    missing_folds = [fold for fold, count in fold_coverage.items() if count == 0]
    evidence_complete = not missing_folds and len(paired) >= 63

    if paired.empty:
        return {
            "status": "UNAVAILABLE",
            "evidence_status": "INCOMPLETE",
            "reason": "No paired Target B / H20 / Ridge vs RS OOS dates found.",
        }

    if paired["formation_date"].duplicated(keep=False).any():
        return {
            "status": "UNAVAILABLE",
            "evidence_status": "INCOMPLETE",
            "reason": "The same formation date appears in multiple OOS folds; fold boundaries are not disjoint.",
        }

    fold_coverage = {
        fold: int(paired["fold_id"].eq(fold).sum())
        for fold in OOS_FOLDS
    }
    missing_folds = [fold for fold, count in fold_coverage.items() if count == 0]
    evidence_complete = not missing_folds and len(paired) >= 63

    paired["delta"] = paired["ridge_lift"] - paired["rs_lift"]
    last_date = pd.Timestamp(paired["formation_date"].max()).normalize()
    metrics = {}
    for window in (63, 126, 252):
        sample = paired.tail(window)
        metrics[str(window)] = {
            "n_dates": int(len(sample)),
            "ridge_mean_lift": float(sample["ridge_lift"].mean()),
            "rs_mean_lift": float(sample["rs_lift"].mean()),
            "ridge_minus_rs_mean_lift": float(sample["delta"].mean()),
            "ridge_positive_lift_share": float((sample["ridge_lift"] > 0).mean()),
        }

    age_days = int((as_of_date.normalize() - last_date).days)
    n = len(paired)
    latest_63 = metrics["63"]["ridge_minus_rs_mean_lift"]
    latest_126 = metrics["126"]["ridge_minus_rs_mean_lift"]
    performance_degraded = n >= 63 and latest_63 <= 0 and latest_126 <= 0

    # final_lockbox is included for historical coverage only; it is not an
    # untouched confirmatory sample because it was previously inspected.
    if not evidence_complete:
        status = "INCOMPLETE"
        missing_text = ", ".join(missing_folds) if missing_folds else "at least 63 paired dates are required"
        reason = (
            "Full historical OOS coverage is incomplete: "
            + missing_text
            + ". The monitor must not be presented as a complete OOS record."
        )
    elif age_days > 365:
        status = "STALE"
        reason = (
            f"Latest available OOS observation is {age_days} calendar days old. "
            "Historical performance cannot be used as a current degradation verdict."
        )
    elif n < 63:
        status = "UNAVAILABLE"
        reason = f"Only {n} paired OOS dates; fewer than 63 required for monitoring."
    elif performance_degraded:
        status = "DEGRADED"
        reason = (
            "Ridge mean Top-10 lift has not exceeded frozen RS in both trailing "
            "63- and 126-date OOS windows."
        )
    else:
        status = "HEALTHY"
        reason = "Trailing historical OOS lift remains positive relative to the frozen RS comparator."

    return {
        "status": status,
        "evidence_status": "COMPLETE" if evidence_complete else "INCOMPLETE",
        "last_oos_date": str(last_date.date()),
        "age_calendar_days": age_days,
        "paired_oos_dates": n,
        "fold_coverage": fold_coverage,
        "required_folds": list(OOS_FOLDS),
        "missing_folds": missing_folds,
        "performance_degraded": performance_degraded,
        "windows": metrics,
        "reason": reason,
        "lockbox_note": (
            "final_lockbox is included for historical coverage only. It was previously inspected "
            "and is not an untouched independent confirmation sample."
        ),
        "interpretation": (
            "Historical walk-forward and lockbox diagnostic only. It is not a live estimate of current expected return "
            "and does not automatically change position sizing."
        ),
    }


def evaluate_degradation(signals: dict, metrics_path: Path) -> dict:
    as_of = pd.Timestamp(signals["as_of_date"])
    shared = signals["shared"]
    rs = signals["rs"]
    ridge = signals["ridge"]

    rs_status = rs["status"]
    rs_reasons = []
    if shared["latest_cohort_size"] < 10:
        rs_status = "BLOCKED"
        rs_reasons.append("Current PIT cohort has fewer than ten securities.")
    if rs["diagnostics"]["candidate_count"] < 10:
        rs_status = "BLOCKED"
        rs_reasons.append("Fewer than ten securities have a valid 240/60 RS score.")
    elif rs["diagnostics"]["candidate_count"] < shared["latest_cohort_size"] * 0.8:
        rs_status = _merge_status(rs_status, "DEGRADED")
        rs_reasons.append("RS feature coverage is below 80% of the current PIT cohort.")

    ridge_status = ridge["status"]
    ridge_reasons = []
    train_rows = int(ridge["diagnostics"].get("training_rows", 0))
    if ridge_status == "HEALTHY" and train_rows < 1000:
        ridge_status = "DEGRADED"
        ridge_reasons.append(
            f"Training sample has {train_rows} rows, below the 1,000-row monitoring threshold."
        )
    candidate_count = int(ridge["diagnostics"].get("candidate_count", 0))
    cohort_size = int(shared["latest_cohort_size"])
    if candidate_count < cohort_size * 0.8:
        ridge_status = _merge_status(ridge_status, "DEGRADED")
        ridge_reasons.append("Ridge complete-case coverage is below 80% of the current PIT cohort.")
    prediction_std = ridge["diagnostics"].get("prediction_std")
    if prediction_std is not None and (not np.isfinite(prediction_std) or prediction_std <= 1e-12):
        ridge_status = "BLOCKED"
        ridge_reasons.append("Ridge prediction cross-section is degenerate.")

    historical = _historical_oos_monitor(metrics_path, as_of)
    if historical["status"] == "DEGRADED":
        ridge_status = _merge_status(ridge_status, "DEGRADED")
        ridge_reasons.append("Recent historical OOS comparison: " + historical["reason"])
    elif historical["status"] == "STALE":
        ridge_reasons.append(
            "Historical OOS evidence is stale and does not change current Ridge signal status: "
            + historical["reason"]
        )
    elif historical["status"] in {"UNAVAILABLE", "INCOMPLETE"}:
        ridge_reasons.append(
            "Historical OOS evidence is not complete; current signal health is reported separately: "
            + historical["reason"]
        )

    if ridge_status == "HEALTHY" and not any(
        reason.startswith("Historical OOS") or reason.startswith("Recent historical OOS")
        for reason in ridge_reasons
    ):
        ridge_reasons.append("Current training, data and cross-sectional signal checks are within limits.")
    if not rs_reasons:
        rs_reasons.append("Current RS signal has at least ten valid candidates.")

    return {
        "overall_status": _overall_status(rs_status, ridge_status),
        "rs": {"status": rs_status, "reasons": rs_reasons},
        "ridge": {
            "status": ridge_status,
            "reasons": ridge_reasons,
            "historical_oos": historical,
            "research_evidence_status": historical.get("evidence_status", "INCOMPLETE"),
        },
        "policy": {
            "blocked_source_is_not_used": True,
            "no_automatic_fallback": True,
            "no_score_blending": True,
            "no_position_sizing": True,
            "stale_historical_oos_does_not_degrade_current_signal": True,
            "incomplete_oos_must_not_receive_full_research_evidence_credit": True,
        },
    }
