from __future__ import annotations

import pandas as pd

from ...linear.data import TARGET_IDS
from ...linear.features import MATCHING_SOURCE

OWN_L1 = (
    "own_cum_return_5",
    "own_cum_return_20",
    "own_cum_return_60",
    "own_std_63",
    "own_std_ratio_63_252",
)
L2 = (
    "l2_own_skew_252",
    "l2_own_excess_kurtosis_252",
    "l2_downside_upside_ratio_63",
    "l2_lower_tail_frequency_63",
    "l2_upper_tail_frequency_63",
)


def features_for_target(target_id: str) -> list[str]:
    source = MATCHING_SOURCE[target_id]
    return [
        *OWN_L1,
        f"ext_{source}_return_lag_1",
        *L2,
        f"l2_interaction_{source}",
    ]


def build_registry() -> pd.DataFrame:
    rows = []
    for ticker in TARGET_IDS:
        source = MATCHING_SOURCE[ticker]
        names = features_for_target(ticker)
        for name in names:
            layer = "L2" if name.startswith("l2_") else "L1"
            rows.append({
                "instrument_id": ticker,
                "feature_name": name,
                "layer": layer,
                "source_instrument": source if name.startswith(("ext_", "l2_interaction_")) else ticker,
                "formula_id": name,
                "provenance": (
                    "EDA Layer 2: distribution/tails and conditional dependence"
                    if layer == "L2"
                    else "EDA Layer 1: own-series dynamics/scale and approved cross-market pair"
                ),
                "point_in_time": True,
                "continuity_safe": True,
                "availability_policy": "80% feature coverage; 80% complete-case rows",
            })
    result = pd.DataFrame(rows)
    if result.groupby("instrument_id").size().ne(12).any():
        raise AssertionError("Phase 3 registry must contain exactly 12 features per target")
    return result
