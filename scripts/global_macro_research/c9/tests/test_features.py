from __future__ import annotations

import unittest
import numpy as np
import pandas as pd

from scripts.global_macro_research.c9.features import (
    FEATURES_BY_CELL, build_feature_matrix,
)


def fixture(n=150):
    rows = []
    for target in ("NASDAQ100_INDEX", "BTCUSDT_SPOT"):
        for i in range(n):
            start = pd.Timestamp("2020-01-01") + pd.Timedelta(days=i)
            end = start + pd.Timedelta(days=1)
            rows.append({
                "target_id": target, "decision_date": (end + pd.Timedelta(days=1)).date().isoformat(),
                "interval_start_date": start.date().isoformat(),
                "interval_end_date": end.date().isoformat(),
                "status": "OK",
                "factor_component": 0.001 * np.sin(i / 5) + 0.0001,
                "residual_component": 0.002 * np.cos(i / 7) - 0.0001,
            })
    return pd.DataFrame(rows)


class FrozenFeatureTests(unittest.TestCase):
    def test_only_frozen_stream_vectors_are_registered(self):
        self.assertEqual(FEATURES_BY_CELL[("NASDAQ100_INDEX", "FACTOR", 5)],
                         ("MOM5", "TREND60", "RV_RATIO20_60"))
        self.assertEqual(FEATURES_BY_CELL[("BTCUSDT_SPOT", "FACTOR", 20)],
                         ("MOM60", "RV_RATIO20_60"))
        self.assertEqual(len(FEATURES_BY_CELL), 8)

    def test_warmup_and_feature_values(self):
        result = build_feature_matrix(fixture())
        nq = result.loc[result["target_id"].eq("NASDAQ100_INDEX")
                        & result["stream"].eq("FACTOR")].reset_index(drop=True)
        self.assertTrue(nq.loc[:118, "feature_reason_code"].eq("INSUFFICIENT_LOOKBACK").all())
        self.assertTrue(nq.loc[119:, "feature_status"].eq("OK").all())
        self.assertTrue(np.isfinite(nq.loc[119:, "MOM5"]).all())
        self.assertTrue(np.isfinite(nq.loc[119:, "TREND60"]).all())
        self.assertTrue(np.isfinite(nq.loc[119:, "RV_RATIO20_60"]).all())

    def test_calendar_gap_in_common_sequence_does_not_reset_lookback(self):
        frame = fixture(n=220)
        # BTC-only intervals (for example, weekends) are excluded before this
        # canonical common-interval sequence is built. A calendar gap between
        # retained common intervals is therefore not itself a sequence break.
        # Move this row and all following rows forward together so the
        # canonical order remains unchanged and every decision stays after
        # its own completed interval. This creates a real calendar gap between
        # retained common intervals without moving the test row to the tail.
        for column in ("interval_start_date", "interval_end_date", "decision_date"):
            dates = pd.to_datetime(frame.loc[100:219, column])
            frame.loc[100:219, column] = (
                dates + pd.Timedelta(days=10)
            ).dt.strftime("%Y-%m-%d").to_numpy()
        result = build_feature_matrix(frame)
        nq = result.loc[result["target_id"].eq("NASDAQ100_INDEX")
                        & result["stream"].eq("FACTOR")].reset_index(drop=True)
        self.assertEqual(nq.loc[219, "feature_status"], "OK")

    def test_non_ok_component_resets_full_lookback(self):
        frame = fixture(n=221)
        frame.loc[100, "status"] = "INSUFFICIENT_HISTORY"
        result = build_feature_matrix(frame)
        nq = result.loc[result["target_id"].eq("NASDAQ100_INDEX")
                        & result["stream"].eq("FACTOR")].reset_index(drop=True)
        self.assertEqual(nq.loc[100, "feature_reason_code"], "COMPONENT_NOT_OK_OR_NONFINITE")
        self.assertEqual(nq.loc[101, "feature_reason_code"], "WARMUP_AFTER_CONTINUITY_BREAK")
        self.assertTrue(nq.loc[102:219, "feature_reason_code"].eq("INSUFFICIENT_LOOKBACK").all())
        self.assertEqual(nq.loc[220, "feature_status"], "OK")


if __name__ == "__main__":
    unittest.main()
