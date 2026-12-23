from __future__ import annotations

import numpy as np
import pandas as pd

from .config import (
    ELIGIBLE_FEATURE_STATUSES, ELIGIBLE_PIT_STATUS, FACTOR_IDS,
    PRICE_IDS, TARGET_IDS, YIELD_IDS,
)


def _transformed_value(frame: pd.DataFrame) -> pd.Series:
    result = pd.Series(np.nan, index=frame.index, dtype=float)
    price_mask = frame["instrument_id"].isin(PRICE_IDS)
    yield_mask = frame["instrument_id"].isin(YIELD_IDS)

    simple_returns = pd.to_numeric(
        frame.loc[price_mask, "feature_return"], errors="coerce"
    )
    valid_price = simple_returns > -1.0
    result.loc[simple_returns.index[valid_price]] = np.log1p(
        simple_returns.loc[valid_price]
    )

    yield_changes = pd.to_numeric(
        frame.loc[yield_mask, "feature_yield_change_bps"], errors="coerce"
    )
    result.loc[yield_changes.index] = yield_changes
    return result


def align_common_intervals(
    features: pd.DataFrame,
    target_id: str,
) -> tuple[pd.DataFrame, dict]:
    """Align one target and four factors on exact PIT interval endpoints."""
    if target_id not in TARGET_IDS:
        raise ValueError(f"Unsupported C9 target: {target_id}")

    required = (target_id,) + FACTOR_IDS
    frame = features.loc[features["instrument_id"].isin(required)].copy()
    raw_counts = frame.groupby("instrument_id").size().to_dict()
    frame["value"] = _transformed_value(frame)
    frame["feature_age_days"] = pd.to_numeric(
        frame["feature_age_days"], errors="coerce"
    )
    frame["feature_change_interval_days"] = pd.to_numeric(
        frame["feature_change_interval_days"], errors="coerce"
    )

    valid = (
        frame["feature_status"].isin(ELIGIBLE_FEATURE_STATUSES)
        & frame["pit_eligibility"].eq(ELIGIBLE_PIT_STATUS)
        & frame["feature_change_start_date"].notna()
        & frame["feature_change_end_date"].notna()
        & frame["feature_change_interval_days"].gt(0)
        & frame["feature_age_days"].notna()
        & frame["feature_age_days"].ge(0)
        & frame["source_observation_date"].notna()
        & frame["source_observation_date"].astype(str).eq(
            frame["feature_change_end_date"].astype(str)
        )
        & frame["decision_date"].astype(str).gt(
            frame["feature_change_end_date"].astype(str)
        )
        & frame["value"].notna()
        & np.isfinite(frame["value"])
    )
    eligible = frame.loc[valid].copy()
    eligible["feature_change_start_date"] = eligible["feature_change_start_date"].astype(str)
    eligible["feature_change_end_date"] = eligible["feature_change_end_date"].astype(str)
    calculated_interval_days = (
        pd.to_datetime(eligible["feature_change_end_date"])
        - pd.to_datetime(eligible["feature_change_start_date"])
    ).dt.days
    calculated_age_days = (
        pd.to_datetime(eligible["decision_date"])
        - pd.to_datetime(eligible["source_observation_date"])
    ).dt.days
    eligible = eligible.loc[
        eligible["feature_change_interval_days"].eq(calculated_interval_days)
        & eligible["feature_age_days"].eq(calculated_age_days)
    ].copy()

    keys = ["decision_date", "feature_change_start_date", "feature_change_end_date"]
    values = eligible.pivot(index=keys, columns="instrument_id", values="value")
    ages = eligible.pivot(index=keys, columns="instrument_id", values="feature_age_days")
    values = values.reindex(columns=required)
    complete_mask = values.notna().all(axis=1)
    complete = values.loc[complete_mask].copy()

    if complete.empty:
        result = pd.DataFrame(columns=[
            "decision_date", "interval_start_date", "interval_end_date",
            "target_return", *FACTOR_IDS, "max_feature_age_days",
            *[f"age_{iid}" for iid in required],
        ])
        return result, {
            "raw_feature_rows": raw_counts,
            "eligible_rows": eligible.groupby("instrument_id").size().to_dict(),
            "complete_decision_interval_groups": 0,
            "deduplicated_common_intervals": 0,
            "unmatched_or_invalid_groups": int(len(values)),
        }

    complete = complete.reset_index()
    age_matrix = ages.reindex(
        index=pd.MultiIndex.from_frame(complete[keys]), columns=required
    ).to_numpy(dtype=float)
    complete["max_feature_age_days"] = np.nanmax(age_matrix, axis=1)
    for idx, iid in enumerate(required):
        complete[f"age_{iid}"] = age_matrix[:, idx]

    complete = complete.rename(columns={
        "feature_change_start_date": "interval_start_date",
        "feature_change_end_date": "interval_end_date",
        target_id: "target_return",
    })
    complete = complete.sort_values(
        ["decision_date", "interval_end_date", "interval_start_date"]
    )
    before_dedup = len(complete)
    complete = complete.drop_duplicates(
        subset=["interval_start_date", "interval_end_date"], keep="first"
    )
    complete = complete.sort_values(
        ["interval_end_date", "interval_start_date", "decision_date"]
    ).reset_index(drop=True)

    diagnostics = {
        "raw_feature_rows": raw_counts,
        "eligible_rows": eligible.groupby("instrument_id").size().to_dict(),
        "complete_decision_interval_groups": int(complete_mask.sum()),
        "deduplicated_common_intervals": int(len(complete)),
        "duplicate_stale_interval_groups_removed": int(before_dedup - len(complete)),
        "unmatched_or_invalid_groups": int(len(values) - int(complete_mask.sum())),
    }
    return complete, diagnostics
