import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.stage2_p5_common import (
    BLOCK_SIZE, PAIRS, build_blocks, build_pair_intervals, fisher_z,
    holm_adjust, rowwise_corr, slope_with_intercept,
)
from scripts.global_macro_research.stage2_p5_experiment import (
    circular_shift_null, holm_adjust as experiment_holm_adjust,
)


def make_interval_rows(n=240, segment=0, start="2020-01-01"):
    dates = pd.date_range(start, periods=n + 1, freq="D")
    rows = []
    rng = np.random.default_rng(11)
    x = rng.normal(0, 0.01, n)
    y = 0.4 * x + rng.normal(0, 0.01, n)
    for i in range(n):
        rows.append({
            "start": dates[i], "end": dates[i + 1],
            "left_return": float(x[i]), "right_return": float(y[i]),
            "left_segment": segment, "right_segment": segment,
            "segment_id": segment,
            "availability_decision": dates[i + 1] + pd.Timedelta(days=1),
            "availability_timestamp_utc": f"{(dates[i + 1] + pd.Timedelta(days=1)).strftime('%Y-%m-%d')}T00:05:00Z",
            "source_age_days": 1,
        })
    return rows


class P5CommonTests(unittest.TestCase):
    def test_fixed_pair_family_has_seven_pairs_and_expected_ids(self):
        self.assertEqual(len(PAIRS), 7)
        self.assertEqual(PAIRS["NASDAQ100_SP500"], ("NASDAQ100_INDEX", "SP500_INDEX"))
        self.assertEqual(PAIRS["BTC_ETH"], ("BTCUSDT_SPOT", "ETHUSDT_SPOT"))
        self.assertEqual(PAIRS["BRENT_COPPER"], ("BRENT_FUT_YAHOO", "COPPER_FUT_YAHOO"))

    def test_exact_common_intervals_and_freshness(self):
        dates = pd.date_range("2024-01-01", periods=5, freq="D")
        left = {"intervals": [
            {"start": dates[i], "end": dates[i + 1], "return": 0.01 * (i + 1), "segment": 0}
            for i in range(4)
        ]}
        right = {"intervals": [
            {"start": dates[i], "end": dates[i + 1], "return": -0.01 * (i + 1), "segment": 0}
            for i in (0, 1, 3)
        ]}
        decisions = pd.date_range("2024-01-02", periods=5, freq="D")
        rows, meta = build_pair_intervals(left, right, decisions, max_age_days=3)
        self.assertEqual(len(rows), 3)
        self.assertEqual(meta["exact_common_intervals_before_freshness"], 3)
        self.assertEqual(rows[0]["segment_id"], 0)
        self.assertEqual(rows[1]["segment_id"], 0)
        self.assertEqual(rows[2]["segment_id"], 1)

    def test_stale_intervals_are_excluded_and_break_continuity(self):
        dates = pd.date_range("2024-01-01", periods=4, freq="D")
        left = {"intervals": [
            {"start": dates[i], "end": dates[i + 1], "return": 0.01, "segment": 0}
            for i in range(3)
        ]}
        right = {"intervals": [
            {"start": dates[i], "end": dates[i + 1], "return": 0.02, "segment": 0}
            for i in range(3)
        ]}
        # No decision until Jan 10: every source interval is stale (>3 days).
        rows, meta = build_pair_intervals(left, right, [pd.Timestamp("2024-01-10")], max_age_days=3)
        self.assertEqual(rows, [])
        self.assertEqual(meta["freshness_exclusions"]["stale_at_decision"], 3)

    def test_nonoverlapping_80_blocks_use_first60_then_final20(self):
        rows = make_interval_rows(240)
        blocks, meta = build_blocks(rows, "TEST")
        self.assertEqual(len(blocks), 3)
        self.assertEqual([b["block_no"] for b in blocks], [0, 1, 2])
        self.assertEqual(blocks[0]["block_observation_n"], 80)
        self.assertEqual(blocks[0]["feature_end"], rows[59]["end"].strftime("%Y-%m-%d"))
        self.assertEqual(blocks[0]["target_start"], rows[60]["start"].strftime("%Y-%m-%d"))
        self.assertEqual(blocks[0]["target_end"], rows[79]["end"].strftime("%Y-%m-%d"))
        self.assertGreater(
            blocks[0]["target_available_timestamp_utc"],
            blocks[0]["feature_available_timestamp_utc"],
        )
        self.assertEqual(blocks[1]["interval_start"], rows[80]["start"].strftime("%Y-%m-%d"))
        self.assertEqual(meta["valid_blocks"], 3)

    def test_target_must_become_available_after_feature(self):
        rows = make_interval_rows(160)
        rows[79]["availability_decision"] = rows[59]["availability_decision"]
        blocks, meta = build_blocks(rows, "TEST")
        self.assertEqual([b["block_no"] for b in blocks], [1])
        self.assertEqual(meta["blocks_rejected_target_not_future_at_feature_availability"], 1)

    def test_segments_shorter_than_160_are_excluded(self):
        rows = make_interval_rows(159)
        blocks, meta = build_blocks(rows, "TEST")
        self.assertEqual(blocks, [])
        self.assertEqual(meta["segments_excluded_shift_too_short"], 1)

    def test_fisher_transform_and_rowwise_correlation(self):
        self.assertAlmostEqual(fisher_z(0.0), 0.0)
        a = np.array([[1.0, 2.0, 3.0], [1.0, 1.0, 1.0]])
        b = np.array([[2.0, 4.0, 6.0], [1.0, 2.0, 3.0]])
        out = rowwise_corr(a, b)
        self.assertAlmostEqual(out[0], 1.0)
        self.assertTrue(np.isnan(out[1]))

    def test_holm_adjustment_is_monotone_and_keeps_family(self):
        # Regression: the experiment module must expose the helper it calls in run().
        self.assertIs(experiment_holm_adjust, holm_adjust)
        out = holm_adjust({"a": 0.001, "b": 0.02, "c": 1.0})
        self.assertAlmostEqual(out["a"], 0.003)
        self.assertAlmostEqual(out["b"], 0.04)
        self.assertAlmostEqual(out["c"], 1.0)

    def test_slope_with_intercept(self):
        x = np.arange(10, dtype=float)
        y = 2.0 + 3.0 * x
        self.assertAlmostEqual(slope_with_intercept(x, y), 3.0)


class P5CircularShiftTests(unittest.TestCase):
    def test_circular_shift_null_is_reproducible_and_returns_requested_reps(self):
        rows = make_interval_rows(800)
        blocks, _ = build_blocks(rows, "TEST")
        beta = slope_with_intercept(
            np.asarray([b["feature_fisher_z"] for b in blocks]),
            np.asarray([b["target_fisher_z"] for b in blocks]),
        )
        a, a_rows = circular_shift_null(rows, beta, repetitions=100, seed=29)
        b, b_rows = circular_shift_null(rows, beta, repetitions=100, seed=29)
        self.assertEqual(len(a), 100)
        np.testing.assert_allclose(a, b)
        self.assertEqual(a_rows, b_rows)
        self.assertTrue(all(row["segment_offsets"] for row in a_rows))
        for row in a_rows:
            offset = int(row["segment_offsets"].split(":")[1])
            expected_n = 10 - int(offset % BLOCK_SIZE != 0)
            self.assertEqual(row["valid_block_n"], expected_n)

    def test_circular_shift_rejects_segments_too_short(self):
        rows = make_interval_rows(159)
        null, records = circular_shift_null(rows, observed_beta=0.1, repetitions=10, seed=29)
        self.assertEqual(len(null), 0)
        self.assertEqual(records, [])


if __name__ == "__main__":
    unittest.main()
