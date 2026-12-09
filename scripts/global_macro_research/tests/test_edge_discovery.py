import sys
import unittest
from pathlib import Path

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from edge_discovery import (
    acf_table,
    association,
    deduplicate_pairs,
    average_ranks,
    return_series,
    trailing_move,
    trailing_moves,
    instrument_group,
    TRADABLE_ASSET_IDS,
    NONTRADABLE_MARKER_IDS,
    LOOKBACKS,
    HORIZONS,
)


class EdgeDiscoveryTests(unittest.TestCase):
    def test_expanded_research_grid_covers_long_horizons(self):
        self.assertEqual(LOOKBACKS, (1, 2, 3, 5, 10, 20, 40, 60, 120, 240))
        self.assertEqual(HORIZONS, (1, 5, 20, 60))

    def test_tradable_assets_and_markers_are_classified_separately(self):
        self.assertEqual(instrument_group("SP500_INDEX"), "tradable_asset")
        self.assertEqual(instrument_group("RGBI"), "tradable_asset")
        self.assertEqual(instrument_group("BRENT_FUT_YAHOO"), "tradable_asset")
        self.assertEqual(instrument_group("VIX"), "nontradable_marker")
        self.assertEqual(instrument_group("US13W"), "nontradable_marker")

    def test_price_returns_are_logarithmic(self):
        rows = [
            {"observation_date": "2020-01-01", "close": 100.0, "status": "USABLE", "continuity_segment": 0},
            {"observation_date": "2020-01-02", "close": 110.0, "status": "USABLE", "continuity_segment": 0},
            {"observation_date": "2020-01-03", "close": 121.0, "status": "USABLE", "continuity_segment": 0},
        ]
        values, dates, segments = return_series(rows, "SP500_INDEX")
        self.assertEqual(list(dates), ["2020-01-02", "2020-01-03"])
        self.assertTrue(np.allclose(values, [np.log(1.1), np.log(1.1)]))
        self.assertEqual(list(segments), [0, 0])

    def test_yields_use_basis_point_changes_not_log_returns(self):
        rows = [
            {"observation_date": "2020-01-01", "close": 1.50, "status": "USABLE", "continuity_segment": 0},
            {"observation_date": "2020-01-02", "close": 1.55, "status": "USABLE", "continuity_segment": 0},
        ]
        values, _, _ = return_series(rows, "US10Y")
        self.assertAlmostEqual(values[0], 0.5)

    def test_masked_continuity_break_is_not_bridged(self):
        rows = [
            {"observation_date": "2020-01-01", "close": 100.0, "status": "USABLE", "continuity_segment": 0},
            {"observation_date": "2020-01-02", "close": None, "status": "MASKED", "continuity_segment": 0},
            {"observation_date": "2020-01-03", "close": 150.0, "status": "USABLE", "continuity_segment": 1},
            {"observation_date": "2020-01-04", "close": 165.0, "status": "USABLE", "continuity_segment": 1},
        ]
        values, dates, segments = return_series(rows, "SP500_INDEX")
        self.assertEqual(len(values), 1)
        self.assertAlmostEqual(values[0], np.log(1.1))
        self.assertEqual(list(dates), ["2020-01-04"])
        self.assertEqual(list(segments), [1])

    def test_trailing_momentum_uses_only_observations_before_decision(self):
        rows = [
            {"observation_date": "2020-01-01", "close": 100.0, "continuity_segment": 0},
            {"observation_date": "2020-01-02", "close": 110.0, "continuity_segment": 0},
            {"observation_date": "2020-01-03", "close": 121.0, "continuity_segment": 0},
        ]
        value = trailing_move(rows, "2020-01-03", 1, "SP500_INDEX")
        self.assertAlmostEqual(value, np.log(1.1))

    def test_vectorized_trailing_momentum_matches_scalar_and_respects_asof(self):
        rows = [
            {"observation_date": "2020-01-01", "close": 100.0, "continuity_segment": 0},
            {"observation_date": "2020-01-02", "close": 110.0, "continuity_segment": 0},
            {"observation_date": "2020-01-03", "close": 121.0, "continuity_segment": 0},
        ]
        values = trailing_moves(rows, ["2020-01-02", "2020-01-03", "2020-01-04"], 1, "SP500_INDEX")
        self.assertTrue(np.isnan(values[0]))
        self.assertAlmostEqual(values[1], np.log(1.1))
        self.assertAlmostEqual(values[2], np.log(1.1))

    def test_trailing_momentum_does_not_cross_segments(self):
        rows = [
            {"observation_date": "2020-01-01", "close": 100.0, "continuity_segment": 0},
            {"observation_date": "2020-01-02", "close": 110.0, "continuity_segment": 0},
            {"observation_date": "2020-01-03", "close": 121.0, "continuity_segment": 1},
        ]
        self.assertIsNone(trailing_move(rows, "2020-01-04", 2, "SP500_INDEX"))
        vectorized = trailing_moves(rows, ["2020-01-04"], 2, "SP500_INDEX")
        self.assertTrue(np.isnan(vectorized[0]))

    def test_average_ranks_handle_ties(self):
        ranks = average_ranks(np.asarray([10.0, 20.0, 20.0, 30.0]))
        self.assertTrue(np.allclose(ranks, [1.0, 2.5, 2.5, 4.0]))

    def test_association_reports_both_continuation_and_reversal_rates(self):
        result = association([1, 2, 3, 4], [-1, -2, -3, -4])
        self.assertAlmostEqual(result["spearman"], -1.0)
        self.assertAlmostEqual(result["sign_agreement"], 0.0)
        self.assertAlmostEqual(result["sign_reversal"], 1.0)

    def test_repeated_calendar_labels_for_same_intervals_are_deduplicated(self):
        x, y = deduplicate_pairs(
            [0.1, 0.1, 0.2, 0.1],
            [0.3, 0.3, 0.4, 0.5],
            [
                ("p0", "p1", "t0", "t1"),
                ("p0", "p1", "t0", "t1"),
                ("p1", "p2", "t1", "t2"),
                ("p0", "p1", "t0", "t3"),
            ],
        )
        self.assertTrue(np.allclose(x, [0.1, 0.2, 0.1]))
        self.assertTrue(np.allclose(y, [0.3, 0.4, 0.5]))

    def test_acf_lag_pairs_do_not_cross_segments(self):
        rows = acf_table("SP500_INDEX", np.asarray([1.0, 2.0, 3.0, 4.0]),
                         np.asarray([0, 0, 1, 1]))
        lag1 = next(row for row in rows if row["lag_observations"] == 1)
        self.assertEqual(lag1["n_pairs"], 2)


if __name__ == "__main__":
    unittest.main()
