import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage2_batch4_data_gate import (
    common_source_intervals, forward_target, trailing_return,
)


def make_series(dates, closes, segments=None):
    dates = pd.to_datetime(dates)
    closes = np.asarray(closes, dtype=float)
    segments = np.asarray(segments if segments is not None else [0] * len(dates), dtype=int)
    intervals = []
    for i in range(1, len(dates)):
        if segments[i] == segments[i - 1]:
            intervals.append({
                "start": dates[i - 1], "end": dates[i],
                "return": float(np.log(closes[i] / closes[i - 1])),
                "segment": int(segments[i]),
            })
    return {"dates": dates, "close": closes, "segments": segments, "intervals": intervals}


class P4DataGateTests(unittest.TestCase):
    def test_common_intervals_require_exact_start_and_end(self):
        a = make_series(["2024-01-01", "2024-01-02", "2024-01-03"], [100, 101, 102])
        b = make_series(["2024-01-01", "2024-01-02", "2024-01-04"], [50, 51, 52])
        c = make_series(["2024-01-01", "2024-01-02", "2024-01-03"], [10, 11, 12])
        out = common_source_intervals({"IMOEX": a, "BRENT_FUT_YAHOO": b, "CNYRUB_TOM": c})
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["start"], pd.Timestamp("2024-01-01"))
        self.assertEqual(out[0]["end"], pd.Timestamp("2024-01-02"))

    def test_shared_anchors_allow_identical_multi_day_interval(self):
        a = make_series(["2024-01-01", "2024-01-02", "2024-01-03"], [100, 101, 102])
        b = make_series(["2024-01-01", "2024-01-03"], [50, 52])
        c = make_series(["2024-01-01", "2024-01-02", "2024-01-03"], [10, 11, 12])
        out = common_source_intervals({"IMOEX": a, "BRENT_FUT_YAHOO": b, "CNYRUB_TOM": c})
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["start"], pd.Timestamp("2024-01-01"))
        self.assertEqual(out[0]["end"], pd.Timestamp("2024-01-03"))
        self.assertAlmostEqual(out[0]["imoex_return"], np.log(102 / 100))
        self.assertAlmostEqual(out[0]["brent_return"], np.log(52 / 50))
        self.assertAlmostEqual(out[0]["cnyrub_return"], np.log(12 / 10))

    def test_common_intervals_exclude_segment_breaks(self):
        a = make_series(["2024-01-01", "2024-01-02", "2024-01-03"], [100, 101, 102], [0, 0, 1])
        b = make_series(["2024-01-01", "2024-01-02", "2024-01-03"], [50, 51, 52])
        c = make_series(["2024-01-01", "2024-01-02", "2024-01-03"], [10, 11, 12])
        out = common_source_intervals({"IMOEX": a, "BRENT_FUT_YAHOO": b, "CNYRUB_TOM": c})
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["end"], pd.Timestamp("2024-01-02"))

    def test_trailing_return_is_strictly_prior_and_requires_continuity(self):
        s = make_series(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"], [100, 101, 102, 103])
        self.assertAlmostEqual(trailing_return(s, "2024-01-04", 2), np.log(102 / 100))
        broken = make_series(["2024-01-01", "2024-01-02", "2024-01-03"], [100, 101, 102], [0, 1, 1])
        self.assertTrue(np.isnan(trailing_return(broken, "2024-01-04", 2)))

    def test_forward_target_starts_after_decision_and_requires_continuity(self):
        s = make_series(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"], [100, 101, 102, 103])
        value, end = forward_target(s, "2024-01-02", 2)
        self.assertAlmostEqual(value, np.log(103 / 101))
        self.assertEqual(end, "2024-01-04")
        broken = make_series(["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"], [100, 101, 102, 103], [0, 0, 1, 1])
        value, _ = forward_target(broken, "2024-01-02", 2)
        self.assertTrue(np.isnan(value))


if __name__ == "__main__":
    unittest.main()
