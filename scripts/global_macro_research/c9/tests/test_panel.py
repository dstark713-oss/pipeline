from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.c9.panel import align_common_intervals


def _fixture() -> pd.DataFrame:
    rows = []
    instruments = (
        "NASDAQ100_INDEX", "BTCUSDT_SPOT", "SP500_INDEX",
        "DXY", "US10Y", "US13W",
    )
    for decision_date, start, end, price_return, yield_change in (
        ("2020-01-03", "2020-01-01", "2020-01-02", 0.01, 1.0),
        ("2020-01-04", "2020-01-01", "2020-01-02", 0.01, 1.0),
        ("2020-01-06", "2020-01-03", "2020-01-05", 0.02, -2.0),
    ):
        for iid in instruments:
            interval_days = (
                pd.Timestamp(end) - pd.Timestamp(start)
            ).days
            age_days = (
                pd.Timestamp(decision_date) - pd.Timestamp(end)
            ).days
            rows.append({
                "decision_date": decision_date,
                "instrument_id": iid,
                "feature_status": "FRESH_PREVIOUS_CALENDAR_DAY",
                "pit_eligibility": "DATE_BASED_APPROXIMATION",
                "source_observation_date": end,
                "feature_age_days": age_days,
                "feature_return": price_return if iid not in {"US10Y", "US13W"} else None,
                "feature_yield_change_bps": yield_change if iid in {"US10Y", "US13W"} else None,
                "feature_change_start_date": start,
                "feature_change_end_date": end,
                "feature_change_interval_days": interval_days,
            })
    rows.append({
        "decision_date": "2020-01-07",
        "instrument_id": "BTCUSDT_SPOT",
        "feature_status": "FRESH_PREVIOUS_CALENDAR_DAY",
        "pit_eligibility": "DATE_BASED_APPROXIMATION",
        "source_observation_date": "2020-01-06",
        "feature_age_days": 1,
        "feature_return": 0.03,
        "feature_yield_change_bps": None,
        "feature_change_start_date": "2020-01-05",
        "feature_change_end_date": "2020-01-06",
        "feature_change_interval_days": 1,
    })
    return pd.DataFrame(rows)


class CommonIntervalAlignmentTests(unittest.TestCase):
    def test_exact_intervals_only_and_stale_duplicates_removed(self):
        aligned, diagnostics = align_common_intervals(_fixture(), "NASDAQ100_INDEX")
        self.assertEqual(len(aligned), 2)
        self.assertEqual(
            aligned[["interval_start_date", "interval_end_date"]].values.tolist(),
            [["2020-01-01", "2020-01-02"], ["2020-01-03", "2020-01-05"]],
        )
        self.assertEqual(aligned.iloc[0]["decision_date"], "2020-01-03")
        self.assertEqual(diagnostics["duplicate_stale_interval_groups_removed"], 1)
        # Coverage is measured against eligible intervals of the selected target.
        self.assertEqual(diagnostics["target_unique_eligible_intervals"], 2)
        self.assertEqual(diagnostics["matched_target_intervals"], 2)
        self.assertEqual(diagnostics["unmatched_target_intervals"], 0)
        self.assertEqual(diagnostics["target_interval_match_rate"], 1.0)

    def test_price_returns_become_log_returns_and_yields_remain_bps(self):
        aligned, diagnostics = align_common_intervals(_fixture(), "BTCUSDT_SPOT")
        # Target instruments are normalized to target_return by the panel contract.
        self.assertAlmostEqual(aligned.iloc[0]["target_return"], np.log1p(0.01))
        self.assertAlmostEqual(aligned.iloc[0]["SP500_INDEX"], np.log1p(0.01))
        self.assertAlmostEqual(aligned.iloc[0]["US10Y"], 1.0)
        self.assertAlmostEqual(aligned.iloc[0]["US13W"], 1.0)
        # The BTC-only interval is a genuine target interval lost to exact matching.
        self.assertEqual(diagnostics["target_unique_eligible_intervals"], 3)
        self.assertEqual(diagnostics["matched_target_intervals"], 2)
        self.assertEqual(diagnostics["unmatched_target_intervals"], 1)
        self.assertAlmostEqual(diagnostics["target_interval_match_rate"], 2 / 3)
        self.assertEqual(diagnostics["target_decision_groups_missing_any_factor"], 1)
        self.assertEqual(
            diagnostics["target_decision_groups_missing_factor"],
            {"SP500_INDEX": 1, "DXY": 1, "US10Y": 1, "US13W": 1},
        )

    def test_unapproved_pit_rows_are_excluded(self):
        frame = _fixture()
        frame.loc[frame["instrument_id"].eq("DXY"), "pit_eligibility"] = "UNVALIDATED_VENDOR_ROLL"
        aligned, _ = align_common_intervals(frame, "NASDAQ100_INDEX")
        self.assertTrue(aligned.empty)


if __name__ == "__main__":
    unittest.main()
