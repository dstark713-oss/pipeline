from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd

from .data import CRYPTO_IDS, TARGET_IDS


def assess_freshness(
    instrument_id: str,
    decision_date: str,
    source_observation_date: str | None,
    calendar_states: dict[tuple[str, str], str],
) -> tuple[str, int | None]:
    """Apply canonical calendar evidence; never infer unrecorded holidays."""
    if not source_observation_date:
        return "NO_PRIOR_USABLE_OBSERVATION", None
    decision = date.fromisoformat(str(decision_date)[:10])
    source = date.fromisoformat(str(source_observation_date)[:10])
    age = (decision - source).days
    if age <= 0:
        return "PIT_DATE_VIOLATION", age
    if age == 1:
        return "FRESH", age
    if instrument_id in CRYPTO_IDS:
        return "FRESHNESS_UNVERIFIED", age

    missing_days = [
        (source + timedelta(days=offset)).isoformat()
        for offset in range(1, age)
    ]
    states = [
        calendar_states.get((instrument_id, day), "NO_CALENDAR_RECORD")
        for day in missing_days
    ]
    if states and all(state == "CLOSED_WEEKEND" for state in states):
        return "CALENDAR_CLOSED", age
    return "FRESHNESS_UNVERIFIED", age


def availability_summary(raw_panel: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict] = []
    for _, row in raw_panel.iterrows():
        item = {"decision_date": row["decision_date"]}
        for window in (1, 5, 20, 60):
            available = 0
            for members in (
                ("SP500_INDEX", "NASDAQ100_INDEX"),
                ("IMOEX",),
                ("BTCUSDT_SPOT", "ETHUSDT_SPOT"),
                ("CNYRUB_TOM",),
                ("RGBI",),
                ("BRENT_FUT_YAHOO",),
                ("GOLD_FUT_YAHOO",),
                ("COPPER_FUT_YAHOO",),
            ):
                if all(np.isfinite(row.get(f"{iid}__h{window}", np.nan)) for iid in members):
                    available += 1
            item[f"available_blocks_h{window}"] = available
        macro_columns = [
            f"{iid}__h{window}"
            for iid in ("DXY", "US10Y", "US5Y", "US13W")
            for window in (5, 20)
        ] + ["US10Y_US5Y_SLOPE__level", "US10Y_US5Y_SLOPE__h5", "US10Y_US5Y_SLOPE__h20"]
        item["available_macro_coordinates"] = sum(
            bool(np.isfinite(row.get(name, np.nan))) for name in macro_columns
        )
        for iid in TARGET_IDS:
            for window in (1, 5, 20, 60):
                item[f"available__{iid}__h{window}"] = bool(
                    np.isfinite(row.get(f"{iid}__h{window}", np.nan))
                )
        for window in (5, 20):
            item[f"complete_target_coordinates_h{window}"] = all(
                np.isfinite(row.get(f"{iid}__h{window}", np.nan)) for iid in TARGET_IDS
            )
        item["complete_target_coordinates_all_windows"] = all(
            np.isfinite(row.get(f"{iid}__h{window}", np.nan))
            for iid in TARGET_IDS for window in (1, 5, 20, 60)
        )
        item["complete_macro_coordinates"] = all(
            np.isfinite(row.get(name, np.nan)) for name in macro_columns
        )
        for window in (5, 20):
            item[f"complete_input_vector_h{window}"] = (
                item[f"complete_target_coordinates_h{window}"]
                and item["complete_macro_coordinates"]
            )
        item["complete_input_vector_all_windows"] = (
            item["complete_target_coordinates_all_windows"]
            and item["complete_macro_coordinates"]
        )
        rows.append(item)
    return pd.DataFrame(rows)
