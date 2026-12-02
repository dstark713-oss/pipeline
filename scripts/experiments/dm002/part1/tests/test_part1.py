from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.experiments.dm002.part1.data import build_future_returns
from scripts.experiments.dm002.part1.features import build_activity_surprise
from scripts.experiments.dm002.part1.statistics import (
    cross_sectional_regression,
    daily_cross_section,
    deterministic_quintiles,
    hac_mean,
)


class DM002Part1Tests(unittest.TestCase):
    def test_future_returns_start_on_next_session(self):
        index = pd.date_range("2020-01-01", periods=5, freq="B")
        returns = pd.DataFrame({"AAA": [0.01, 0.02, 0.03, 0.04, 0.05]}, index=index)
        future = build_future_returns(returns, horizon=2)
        self.assertAlmostEqual(future.iloc[0, 0], 0.02 + 0.03)
        self.assertAlmostEqual(future.iloc[1, 0], 0.03 + 0.04)
        self.assertTrue(np.isnan(future.iloc[-1, 0]))


    def test_future_returns_do_not_bridge_missing_sessions(self):
        index = pd.date_range("2020-01-01", periods=5, freq="B")
        returns = pd.DataFrame({"AAA": [0.01, 0.02, np.nan, 0.04, 0.05]}, index=index)
        future = build_future_returns(returns, horizon=2)
        self.assertTrue(np.isnan(future.iloc[0, 0]))
        self.assertTrue(np.isnan(future.iloc[1, 0]))

    def test_activity_surprise_excludes_current_observation_from_baseline(self):
        history = np.arange(1, 61, dtype=float)
        values = pd.DataFrame({"AAA": np.append(history, 1000.0)})
        signal = build_activity_surprise(values)
        prior = np.log(history)
        median = np.median(prior)
        mad = np.median(np.abs(prior - median))
        expected = (np.log(1000.0) - median) / (1.4826 * mad)
        self.assertAlmostEqual(signal.iloc[-1, 0], expected, places=10)

    def test_zero_mad_produces_missing_signal(self):
        values = pd.DataFrame({"AAA": np.full(65, 100.0)})
        signal = build_activity_surprise(values)
        self.assertTrue(signal.iloc[-1, 0] != signal.iloc[-1, 0])

    def test_quintiles_are_deterministic_and_balanced(self):
        scores = np.repeat(np.arange(10, dtype=float), 5)
        secids = np.array([f"S{i:02d}" for i in range(50)])
        first = deterministic_quintiles(scores, secids)
        second = deterministic_quintiles(scores, secids)
        np.testing.assert_array_equal(first, second)
        np.testing.assert_array_equal(np.bincount(first)[1:], np.full(5, 10))

    def test_calendar_hac_keeps_missing_dates(self):
        values = np.sin(np.arange(100, dtype=float) / 5.0) + 0.2
        values[[10, 11, 40, 70]] = np.nan
        result = hac_mean(values, max_lag=4)
        self.assertEqual(result["n"], 96)
        self.assertTrue(np.isfinite(result["p_value"]))


    def test_univariate_cohort_is_not_restricted_by_missing_controls(self):
        date = pd.Timestamp("2020-01-02")
        names = [f"S{i:02d}" for i in range(25)]
        index = pd.DatetimeIndex([date])
        rng = np.random.default_rng(7)
        features = {}
        for column in (
            "activity_surprise", "past_return_20", "past_return_60",
            "past_return_120", "past_return_240", "rv60", "log_mean_value_60",
        ):
            features[column] = pd.DataFrame(
                [rng.normal(size=25)], index=index, columns=names
            )
        # Six securities retain a valid activity signal but lack one control.
        features["rv60"].loc[date, names[-6:]] = np.nan
        future = pd.DataFrame([rng.normal(size=25)], index=index, columns=names)
        metrics, regression = daily_cross_section(date, names, features, future)
        self.assertEqual(metrics["n_signal"], 25)
        self.assertEqual(metrics["n_future"], 25)
        self.assertEqual(regression["n_regression"], 19)
        self.assertFalse(regression["regression_valid"])

    def test_conditional_regression_recovers_activity_direction(self):
        rng = np.random.default_rng(42)
        n = 50
        frame = pd.DataFrame({
            "activity_surprise": rng.normal(size=n),
            "past_rr_20": rng.normal(size=n),
            "past_rr_60": rng.normal(size=n),
            "past_rr_120": rng.normal(size=n),
            "past_rr_240": rng.normal(size=n),
            "rv60": rng.lognormal(size=n),
            "log_mean_value_60": rng.normal(size=n),
        })
        frame["future_relative_return"] = 0.01 * frame["activity_surprise"] + rng.normal(0, 0.001, n)
        result = cross_sectional_regression(frame)
        self.assertTrue(result["valid"])
        self.assertGreater(result["coefficients"]["activity_surprise"], 0)


if __name__ == "__main__":
    unittest.main()
