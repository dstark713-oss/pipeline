from __future__ import annotations

import unittest

from scripts.global_macro_research.commodity_roll_sensitivity import (
    classify_intervals,
    make_pairs,
    scenario_values,
    summarize,
    build_targets,
)


class CommodityRollSensitivityTests(unittest.TestCase):
    def test_pairs_respect_continuity_segments(self):
        rows = [
            {"observation_date":"2020-01-30","close":100.0,"status":"USABLE","continuity_segment":0},
            {"observation_date":"2020-01-31","close":110.0,"status":"USABLE","continuity_segment":0},
            {"observation_date":"2020-02-01","close":121.0,"status":"USABLE","continuity_segment":1},
            {"observation_date":"2020-02-02","close":133.1,"status":"USABLE","continuity_segment":1},
        ]
        pairs = make_pairs(rows)
        self.assertEqual([(p["start_date"],p["end_date"]) for p in pairs], [
            ("2020-01-30","2020-01-31"),
            ("2020-02-01","2020-02-02"),
        ])

    def test_month_boundary_is_stress_proxy_not_automatic_mask(self):
        pairs = [
            {"start_date":"2020-01-31","end_date":"2020-02-03","return":0.20,
             "start_close":100.0,"end_close":120.0,"elapsed_days":3},
            {"start_date":"2020-02-03","end_date":"2020-02-04","return":0.01,
             "start_close":120.0,"end_close":121.2,"elapsed_days":1},
        ]
        flags = classify_intervals(pairs)
        boundary = {("2020-01-31","2020-02-03")}
        self.assertEqual(flags["month_boundary"], boundary)
        self.assertEqual(scenario_values(pairs, flags["month_boundary"]), [0.01])
        self.assertEqual(len(pairs), 2)  # original data remain intact

    def test_summary_reports_effective_sample_size_and_tails(self):
        result = summarize([-0.10, 0.0, 0.01, 0.02, 0.15])
        self.assertEqual(result["n"], 5)
        self.assertAlmostEqual(result["max_abs"], 0.15)
        self.assertLess(result["q01"], result["q99"])

    def test_forward_label_is_flagged_if_any_component_interval_is_flagged(self):
        observations = [
            {"observation_date":"2020-01-01","close":100.0,"status":"USABLE","continuity_segment":0},
            {"observation_date":"2020-01-02","close":110.0,"status":"USABLE","continuity_segment":0},
            {"observation_date":"2020-01-03","close":121.0,"status":"USABLE","continuity_segment":0},
            {"observation_date":"2020-01-04","close":133.1,"status":"USABLE","continuity_segment":0},
        ]
        flagged = {("2020-01-01","2020-01-02")}
        result = build_targets(observations, ["2020-01-02"], flagged)
        self.assertEqual(result[1]["valid_labels"], 1)
        self.assertEqual(result[1]["flagged_labels"], 1)
        self.assertEqual(result[1]["stress"], [])
        self.assertAlmostEqual(result[1]["all"][0], 0.1)
        self.assertEqual(result[1]["unique_valid_labels"], 1)
        self.assertEqual(result[1]["unique_flagged_labels"], 1)

    def test_closed_market_decisions_deduplicate_identical_target_paths(self):
        observations = [
            {"observation_date":"2020-01-03","close":100.0,"status":"USABLE","continuity_segment":0},
            {"observation_date":"2020-01-06","close":110.0,"status":"USABLE","continuity_segment":0},
            {"observation_date":"2020-01-07","close":121.0,"status":"USABLE","continuity_segment":0},
        ]
        # Saturday and Sunday decisions both map to Friday-close -> Monday-close.
        result = build_targets(observations, ["2020-01-04", "2020-01-05"], set())
        self.assertEqual(result[1]["valid_labels"], 2)
        self.assertEqual(result[1]["unique_valid_labels"], 1)
        self.assertEqual(len(result[1]["unique_all"]), 1)
        self.assertAlmostEqual(result[1]["unique_all"][0], 0.1)


if __name__ == "__main__":
    unittest.main()
