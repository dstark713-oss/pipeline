from __future__ import annotations

import unittest
import numpy as np
import pandas as pd

from scripts.global_macro_research.c9.labels import build_labels
from scripts.global_macro_research.c9.features import FEATURE_COLUMNS
from scripts.global_macro_research.c9.run_labels import _support_alignment


def fixture(n=40):
    rows = []
    for target in ("NASDAQ100_INDEX", "BTCUSDT_SPOT"):
        for i in range(n):
            start = pd.Timestamp("2020-01-01") + pd.Timedelta(days=i)
            end = start + pd.Timedelta(days=1)
            decision = end + pd.Timedelta(days=1)
            rows.append({
                "target_id": target, "decision_date": decision.date().isoformat(),
                "interval_start_date": start.date().isoformat(),
                "interval_end_date": end.date().isoformat(), "status": "OK",
                "factor_component": 0.01 if i % 2 == 0 else -0.002,
                "residual_component": -0.01 if i % 2 == 0 else 0.003,
            })
    return pd.DataFrame(rows)


class ForwardLabelTests(unittest.TestCase):
    def test_next_h_eligible_intervals_are_used_and_current_row_excluded(self):
        frame = fixture()
        result = build_labels(frame, horizons=(5,))
        row = result.loc[(result["target_id"] == "NASDAQ100_INDEX")
                         & (result["stream"] == "FACTOR")
                         & (result["decision_date"] == frame.iloc[0]["decision_date"])].iloc[0]
        self.assertEqual(row["future_intervals"], 5)
        self.assertEqual(row["future_start_date"], frame.iloc[1]["interval_start_date"])
        self.assertEqual(row["future_end_date"], frame.iloc[5]["interval_end_date"])
        self.assertAlmostEqual(row["future_return_sum"], sum(frame.iloc[1:6]["factor_component"]))

    def test_insufficient_future_support_is_explicit(self):
        result = build_labels(fixture(8), horizons=(5,))
        tail = result.loc[result["decision_date"] == fixture(8).iloc[7]["decision_date"]]
        self.assertTrue(tail["label_status"].eq("INSUFFICIENT_FUTURE_SUPPORT").all())

    def test_nonfinite_component_is_not_an_eligible_future_interval(self):
        frame = fixture(n=12)
        frame.loc[1, "factor_component"] = np.inf
        result = build_labels(frame, horizons=(5,))
        row = result.loc[
            result["target_id"].eq("NASDAQ100_INDEX")
            & result["stream"].eq("FACTOR")
            & result["decision_date"].eq(frame.iloc[0]["decision_date"])
        ].iloc[0]
        self.assertEqual(row["future_intervals"], 5)
        self.assertEqual(row["future_start_date"], frame.iloc[2]["interval_start_date"])

    def test_nonfinite_origin_is_not_emitted_as_an_origin(self):
        frame = fixture(n=12)
        frame.loc[0, "factor_component"] = np.inf
        result = build_labels(frame, horizons=(5,))
        origins = result.loc[
            result["target_id"].eq("NASDAQ100_INDEX")
            & result["stream"].eq("FACTOR")
        ]
        self.assertNotIn(frame.iloc[0]["decision_date"], set(origins["decision_date"]))

    def test_exact_feature_label_origin_intersection(self):
        feature_rows = []
        label_rows = []
        for target in ("NASDAQ100_INDEX", "BTCUSDT_SPOT"):
            for stream in ("FACTOR", "RESIDUAL"):
                for i in range(2):
                    feature_rows.append({
                        "target_id": target,
                        "stream": stream,
                        "decision_date": f"2020-01-{i + 3:02d}",
                        "interval_end_date": f"2020-01-{i + 1:02d}",
                        **{name: 0.1 for name in FEATURE_COLUMNS},
                    })
                for horizon in (5, 20):
                    label_rows.extend([
                        {
                            "target_id": target, "stream": stream, "horizon": horizon,
                            "decision_date": "2020-01-03",
                            "origin_interval_end_date": "2020-01-01",
                            "label_status": "OK",
                        },
                        {
                            "target_id": target, "stream": stream, "horizon": horizon,
                            "decision_date": "2020-01-05",
                            "origin_interval_end_date": "2020-01-02",
                            "label_status": "OK",
                        },
                    ])
        alignment = _support_alignment(
            pd.DataFrame(feature_rows), pd.DataFrame(label_rows)
        )
        for counts in alignment.values():
            self.assertEqual(counts["complete_feature_origins"], 2)
            self.assertEqual(counts["valid_label_origins"], 2)
            self.assertEqual(counts["matched_origins"], 1)
            self.assertEqual(counts["feature_only_origins"], 1)
            self.assertEqual(counts["label_only_origins"], 1)

    def test_origin_must_be_completed_before_decision(self):
        frame = fixture()
        frame.loc[0, "decision_date"] = frame.loc[0, "interval_end_date"]
        with self.assertRaises(ValueError):
            build_labels(frame, horizons=(5,))


if __name__ == "__main__":
    unittest.main()
