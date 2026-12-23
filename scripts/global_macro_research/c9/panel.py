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
    """Align one target and four factors on exact PIT interval endpoints.

    Coverage diagnostics use unique eligible target intervals as the denominator.
    Factor-only intervals are deliberately excluded from target-loss counts.
    """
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
    target_raw = frame.loc[frame["instrument_id"].eq(target_id)].copy()
    target_rejection_reasons = {
        "feature_status_not_eligible": int(
            (~target_raw["feature_status"].isin(ELIGIBLE_FEATURE_STATUSES)).sum()
        ),
        "pit_status_not_eligible": int(
            (~target_raw["pit_eligibility"].eq(ELIGIBLE_PIT_STATUS)).sum()
        ),
        "missing_interval_endpoint": int(
            (target_raw["feature_change_start_date"].isna()
             | target_raw["feature_change_end_date"].isna()).sum()
        ),
        "invalid_interval_days": int(
            (~target_raw["feature_change_interval_days"].gt(0)).sum()
        ),
        "invalid_feature_age": int(
            (~target_raw["feature_age_days"].notna()
             | ~target_raw["feature_age_days"].ge(0)).sum()
        ),
        "missing_or_mismatched_source_date": int(
            (~target_raw["source_observation_date"].notna()
             | ~target_raw["source_observation_date"].astype(str).eq(
                 target_raw["feature_change_end_date"].astype(str)
             )).sum()
        ),
        "decision_not_after_interval": int(
            (~target_raw["decision_date"].astype(str).gt(
                target_raw["feature_change_end_date"].astype(str)
            )).sum()
        ),
        "invalid_or_nonfinite_value": int(
            (~target_raw["value"].notna()
             | ~np.isfinite(target_raw["value"])).sum()
        ),
    }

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
    interval_days_ok = eligible["feature_change_interval_days"].eq(
        calculated_interval_days
    )
    age_days_ok = eligible["feature_age_days"].eq(calculated_age_days)
    target_initially_eligible = eligible.loc[
        eligible["instrument_id"].eq(target_id)
    ]
    target_rejection_reasons["interval_length_metadata_mismatch"] = int(
        (~interval_days_ok.loc[target_initially_eligible.index]).sum()
    )
    target_rejection_reasons["feature_age_metadata_mismatch"] = int(
        (~age_days_ok.loc[target_initially_eligible.index]).sum()
    )
    eligible = eligible.loc[interval_days_ok & age_days_ok].copy()

    keys = ["decision_date", "feature_change_start_date", "feature_change_end_date"]
    interval_keys = ["feature_change_start_date", "feature_change_end_date"]
    values = eligible.pivot(index=keys, columns="instrument_id", values="value")
    ages = eligible.pivot(index=keys, columns="instrument_id", values="feature_age_days")
    values = values.reindex(columns=required)
    complete_mask = values.notna().all(axis=1)
    complete = values.loc[complete_mask].copy()

    target_eligible = eligible.loc[eligible["instrument_id"].eq(target_id)]
    target_interval_frame = target_eligible[interval_keys].drop_duplicates()
    target_interval_keys = set(
        map(tuple, target_interval_frame.to_numpy(dtype=str))
    )
    common_interval_frame = (
        complete.reset_index()[interval_keys].drop_duplicates()
        if not complete.empty
        else pd.DataFrame(columns=interval_keys)
    )
    common_interval_keys = set(
        map(tuple, common_interval_frame.to_numpy(dtype=str))
    )
    matched_target_interval_keys = target_interval_keys & common_interval_keys
    unmatched_target_interval_keys = target_interval_keys - common_interval_keys

    target_decision_keys = set(
        map(tuple, target_eligible[keys].drop_duplicates().to_numpy(dtype=str))
    )
    factor_decision_keys = {
        iid: set(map(tuple, eligible.loc[
            eligible["instrument_id"].eq(iid), keys
        ].drop_duplicates().to_numpy(dtype=str)))
        for iid in FACTOR_IDS
    }
    missing_factor_decision_groups = {
        iid: sum(key not in factor_decision_keys[iid] for key in target_decision_keys)
        for iid in FACTOR_IDS
    }
    missing_any_factor_decision_groups = sum(
        any(key not in factor_decision_keys[iid] for iid in FACTOR_IDS)
        for key in target_decision_keys
    )

    base_diagnostics = {
        "raw_feature_rows": raw_counts,
        "eligible_rows": eligible.groupby("instrument_id").size().to_dict(),
        "target_raw_rows": int(raw_counts.get(target_id, 0)),
        "target_eligible_rows": int(len(target_eligible)),
        "target_unique_eligible_intervals": int(len(target_interval_keys)),
        "matched_target_intervals": int(len(matched_target_interval_keys)),
        "unmatched_target_intervals": int(len(unmatched_target_interval_keys)),
        "target_interval_match_rate": (
            float(len(matched_target_interval_keys) / len(target_interval_keys))
            if target_interval_keys else 0.0
        ),
        "target_decision_interval_groups": int(len(target_decision_keys)),
        "target_decision_groups_missing_any_factor": int(
            missing_any_factor_decision_groups
        ),
        "target_decision_groups_missing_factor": missing_factor_decision_groups,
        "invalid_target_rows": int(
            raw_counts.get(target_id, 0) - len(target_eligible)
        ),
        "target_row_exclusion_reasons_nonexclusive": target_rejection_reasons,
    }

    if complete.empty:
        result = pd.DataFrame(columns=[
            "decision_date", "interval_start_date", "interval_end_date",
            "target_return", *FACTOR_IDS, "max_feature_age_days",
            *[f"age_{iid}" for iid in required],
        ])
        return result, {
            **base_diagnostics,
            "complete_decision_interval_groups": 0,
            "deduplicated_common_intervals": 0,
            "duplicate_stale_interval_groups_removed": 0,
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
        **base_diagnostics,
        "complete_decision_interval_groups": int(complete_mask.sum()),
        "deduplicated_common_intervals": int(len(complete)),
        "duplicate_stale_interval_groups_removed": int(before_dedup - len(complete)),
    }
    return complete, diagnostics
