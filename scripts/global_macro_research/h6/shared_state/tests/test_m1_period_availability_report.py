from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts.global_macro_research.h6.shared_state.m1_period_availability_report import (
    BRANCH_ORDER,
    PERIOD_ORDER,
    build_report,
    load_profile_availability,
)


class M1PeriodAvailabilityReportTests(unittest.TestCase):
    def make_frame(self) -> pd.DataFrame:
        instruments = [f"INSTRUMENT_{index:02d}" for index in range(10)]
        rows = []
        for period_index, period in enumerate(PERIOD_ORDER):
            decision_dates = (1000, 500, 500, 500)[period_index]
            for branch_index, branch in enumerate(BRANCH_ORDER):
                eligible = decision_dates - 100 - branch_index
                for instrument_index, instrument in enumerate(instruments):
                    for horizon in (5, 20):
                        count = max(
                            0,
                            eligible - instrument_index * 7 - (horizon == 20) * 11,
                        )
                        rows.append({
                            "period": period,
                            "branch": branch,
                            "instrument_id": instrument,
                            "horizon": horizon,
                            "decision_dates": decision_dates,
                            "eligible_model_input_dates": eligible,
                            "target_available_dates": decision_dates - 50,
                            "potential_profile_observations": count,
                            "potential_profile_share": count / decision_dates,
                        })
        return pd.DataFrame(rows)

    def test_load_validates_complete_grid_and_report_contains_diagnostics(self):
        frame = self.make_frame()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "availability.csv"
            frame.to_csv(path, index=False)
            loaded = load_profile_availability(path)
        report = build_report(loaded, Path("availability.csv"))
        self.assertIn("Instrument × horizon bottlenecks", report)
        self.assertIn("Horizon attrition", report)
        self.assertIn("Branch comparison", report)
        self.assertIn("does not set period support minima automatically", report)

    def test_rejects_missing_grid_row(self):
        frame = self.make_frame().iloc[:-1]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "availability.csv"
            frame.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "Expected 240 rows"):
                load_profile_availability(path)

    def test_rejects_duplicate_grid_key(self):
        frame = self.make_frame()
        frame.loc[1] = frame.loc[0]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "availability.csv"
            frame.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "duplicate"):
                load_profile_availability(path)

    def test_rejects_impossible_intersection(self):
        frame = self.make_frame()
        frame.loc[0, "potential_profile_observations"] = (
            frame.loc[0, "eligible_model_input_dates"] + 1
        )
        frame.loc[0, "potential_profile_share"] = (
            frame.loc[0, "potential_profile_observations"] / frame.loc[0, "decision_dates"]
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "availability.csv"
            frame.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "cannot exceed eligible"):
                load_profile_availability(path)


if __name__ == "__main__":
    unittest.main()
