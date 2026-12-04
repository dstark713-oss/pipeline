from __future__ import annotations

import math

import numpy as np
import pandas as pd


def build_targets(
    panel: pd.DataFrame,
    close: pd.DataFrame,
    calendar: pd.DatetimeIndex,
    horizons: tuple[int, ...] = (5, 20, 60),
) -> pd.DataFrame:
    """Build A/B/C labels for each frozen formation-date PIT cohort member."""
    required = {"tradedate", "secid"}
    if required - set(panel.columns):
        raise ValueError(f"Panel requires columns: {sorted(required)}")
    if not panel["tradedate"].is_monotonic_increasing:
        panel = panel.sort_values(["tradedate", "secid"])
    if panel.duplicated(["tradedate", "secid"]).any():
        raise ValueError("Duplicate security within a formation-date cohort.")

    calendar = pd.DatetimeIndex(calendar).sort_values().unique()
    close = close.reindex(index=calendar)
    date_positions = {date: i for i, date in enumerate(calendar)}
    records: list[dict] = []

    for formation_date, cohort_frame in panel.groupby("tradedate", sort=True):
        if formation_date not in date_positions:
            raise ValueError(f"Formation date {formation_date} is absent from source calendar.")
        cohort = sorted(cohort_frame["secid"].astype(str).str.upper().unique())
        cohort_size = len(cohort)
        start_pos = date_positions[formation_date]

        for horizon in horizons:
            if horizon <= 0:
                raise ValueError("Horizons must be positive source-calendar session counts.")
            end_pos = start_pos + horizon
            endpoint = calendar[end_pos] if end_pos < len(calendar) else pd.NaT
            if end_pos < len(calendar):
                path = close.reindex(index=calendar[start_pos:end_pos + 1], columns=cohort)
                valid_path = path.notna().all(axis=0) & path.gt(0).all(axis=0)
                outcomes = pd.Series(np.nan, index=cohort, dtype="float64")
                valid_names = valid_path[valid_path].index
                if len(valid_names):
                    outcomes.loc[valid_names] = np.log(
                        path.iloc[-1][valid_names] / path.iloc[0][valid_names]
                    )
            else:
                outcomes = pd.Series(np.nan, index=cohort, dtype="float64")

            valid = outcomes.dropna()
            valid_count = int(valid.size)
            median_outcome = float(valid.median()) if valid_count else np.nan
            percentile = valid.rank(method="average", pct=True) if valid_count else pd.Series(dtype=float)

            top_names: set[str] = set()
            if valid_count:
                top_count = max(1, math.ceil(valid_count * 0.20))
                ordered = (
                    valid.rename("forward_log_return")
                    .rename_axis("secid")
                    .reset_index()
                    .sort_values(
                        ["forward_log_return", "secid"],
                        ascending=[False, True],
                        kind="mergesort",
                    )
                )
                top_names = set(ordered.head(top_count)["secid"].astype(str))

            for secid in cohort:
                value = outcomes.loc[secid]
                status = (
                    "horizon_out_of_range" if end_pos >= len(calendar)
                    else "ok" if pd.notna(value)
                    else "missing_or_invalid_close_in_path"
                )
                records.append({
                    "formation_date": formation_date,
                    "secid": secid,
                    "horizon": int(horizon),
                    "endpoint_date": endpoint,
                    "cohort_size": cohort_size,
                    "valid_outcome_count": valid_count,
                    "forward_log_return": float(value) if pd.notna(value) else np.nan,
                    "target_relative_return": (
                        float(value - median_outcome) if pd.notna(value) else np.nan
                    ),
                    "target_future_percentile": (
                        float(percentile.loc[secid]) if secid in percentile.index else np.nan
                    ),
                    "target_future_top20": (
                        int(secid in top_names) if pd.notna(value) else np.nan
                    ),
                    "outcome_status": status,
                })

    result = pd.DataFrame.from_records(records)
    if result.empty:
        raise ValueError("No target rows were produced.")
    return result.sort_values(
        ["formation_date", "horizon", "secid"]
    ).reset_index(drop=True)
