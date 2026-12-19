from __future__ import annotations

import unittest

import numpy as np

from scripts.global_macro_research.h6.baselines import (
    InstrumentSeries,
    _future_label,
    _interval_return_map,
    _past_window,
    _quintile_labels,
    nearest_neighbor_indices,
    robust_scale_train_test,
)


class BaselinePrimitiveTests(unittest.TestCase):
    def _series(self) -> InstrumentSeries:
        dates = np.asarray(
            ["2026-01-01", "2026-01-02", "2026-01-03", "2026-01-04", "2026-01-05"],
            dtype="datetime64[D]",
        )
        closes = np.asarray([100.0, 101.0, 102.0, 103.0, 104.0])
        segments = np.asarray([0, 0, 0, 0, 0], dtype=int)
        returns = np.asarray([np.nan, 0.01, 0.02, 0.03, 0.04])
        return InstrumentSeries("TEST", dates, closes, segments, returns)

    def test_interval_map_uses_exact_start_and_end_dates(self) -> None:
        mapping = _interval_return_map(self._series())
        self.assertEqual(mapping[("2026-01-01", "2026-01-02")], 0.01)
        self.assertNotIn(("2026-01-01", "2026-01-03"), mapping)

    def test_past_window_rejects_insufficient_history(self) -> None:
        self.assertIsNone(_past_window(self._series(), 2, 5))
        np.testing.assert_allclose(_past_window(self._series(), 4, 3), [0.02, 0.03, 0.04])

    def test_past_window_does_not_cross_continuity_gap(self) -> None:
        series = self._series()
        broken = InstrumentSeries(
            series.instrument_id,
            series.dates,
            series.closes,
            np.asarray([0, 0, 1, 1, 1]),
            np.asarray([np.nan, 0.01, np.nan, 0.03, 0.04]),
        )
        self.assertIsNone(_past_window(broken, 4, 3))

    def test_future_label_returns_cumulative_log_return_and_end_date(self) -> None:
        value, end_date, status = _future_label(self._series(), 2, 1, 2)
        self.assertAlmostEqual(value, 0.05)
        self.assertEqual(str(end_date.date()), "2026-01-04")
        self.assertEqual(status, "OK")

    def test_future_label_rejects_continuity_break(self) -> None:
        series = self._series()
        broken = InstrumentSeries(
            series.instrument_id,
            series.dates,
            series.closes,
            np.asarray([0, 0, 1, 1, 1]),
            np.asarray([np.nan, 0.01, np.nan, 0.03, 0.04]),
        )
        value, _, status = _future_label(broken, 3, 1, 2)
        self.assertTrue(np.isnan(value))
        self.assertEqual(status, "CONTINUITY_BREAK_OR_INVALID_RETURN")

    def test_robust_scaling_is_train_only_and_handles_constant_columns(self) -> None:
        train = np.asarray([[1.0, 5.0], [2.0, 5.0], [3.0, 5.0]])
        test = np.asarray([[100.0, 9.0]])
        scaled_train, scaled_test = robust_scale_train_test(train, test)
        self.assertAlmostEqual(float(np.median(scaled_train[:, 0])), 0.0)
        self.assertTrue(np.isfinite(scaled_test).all())
        self.assertGreater(float(scaled_test[0, 0]), 10.0)

    def test_nearest_neighbors_are_sorted_by_distance(self) -> None:
        train = np.asarray([[0.0], [2.0], [1.0], [5.0]])
        indices, distances = nearest_neighbor_indices(train, np.asarray([1.1]), k=2)
        np.testing.assert_array_equal(indices, [2, 1])
        self.assertLess(distances[0], distances[1])

    def test_quintile_labels_use_training_cutoffs_with_stable_ties(self) -> None:
        cutoffs = np.asarray([1.0, 2.0, 3.0, 4.0])
        labels = _quintile_labels(np.asarray([0.0, 1.0, 1.5, 4.0, 5.0]), cutoffs)
        np.testing.assert_array_equal(labels, [0, 1, 1, 4, 4])


if __name__ == "__main__":
    unittest.main()
