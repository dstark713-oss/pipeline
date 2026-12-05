from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


def _status_rank(status: str) -> int:
    return {"HEALTHY": 0, "DEGRADED": 1, "STALE": 1, "UNAVAILABLE": 1, "BLOCKED": 2}.get(status, 1)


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
            "reason": f"Stage 4 metrics missing columns: {sorted(missing)}",
        }

    daily = daily.copy()
    daily["formation_date"] = pd.to_datetime(daily["formation_date"])
    daily = daily.loc[
        daily["fold_id"].isin(["wf1", "wf2", "wf3", "wf4"])
        & daily["horizon"].eq(20)
        & daily["target"].eq("B")
    ]
    ridge = daily.loc[
        daily["algorithm"].eq("ridge") & daily["feature_spec"].eq("combined_all"),
        ["formation_date", "top10_lift_over_cohort"],
    ].rename(columns={"top10_lift_over_cohort": "ridge_lift"})
    rs = daily.loc[
        daily["algorithm"].eq("external_reference")
        & daily["feature_spec"].eq("frozen_rs_240_60"),
        ["formation_date", "top10_lift_over_cohort"],
    ].rename(columns={"top10_lift_over_cohort": "rs_lift"})
    paired = ridge.merge(rs, on="formation_date", how="inner", validate="one_to_one")
    paired = paired.replace([np.inf, -np.inf], np.nan).dropna(
        subset=["ridge_lift", "rs_lift"]
    ).sort_values("formation_date")
    if paired.empty:
        return {
            "status": "UNAVAILABLE",
            "reason": "No paired Target B / H20 / Ridge vs RS OOS dates found.",
        }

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

    # A stale historical OOS artifact is an evidence-freshness problem, not
    # evidence that today's refitted Ridge signal is degraded.
    if age_days > 365:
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
        "last_oos_date": str(last_date.date()),
        "age_calendar_days": age_days,
        "paired_oos_dates": n,
        "performance_degraded": performance_degraded,
        "windows": metrics,
        "reason": reason,
        "interpretation": (
            "Historical walk-forward diagnostic only. It is not a live estimate of current expected return "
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
    elif historical["status"] == "UNAVAILABLE":
        ridge_reasons.append(
            "Historical OOS diagnostic unavailable; current Ridge signal checks remain independent: "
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
        },
        "policy": {
            "blocked_source_is_not_used": True,
            "no_automatic_fallback": True,
            "no_score_blending": True,
            "no_position_sizing": True,
            "stale_historical_oos_does_not_degrade_current_signal": True,
        },
    }
