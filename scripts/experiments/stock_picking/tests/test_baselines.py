# scripts/experiments/stock_picking/tests/test_baselines.py
import unittest

import pandas as pd

from scripts.experiments.stock_picking.baselines import build_baselines, iter_baseline_batches


class Tests(unittest.TestCase):
    def setUp(self):
        dates = pd.to_datetime(["2024-01-02", "2024-01-03"])
        self.panel = pd.DataFrame([
            dict(tradedate=date, secid=f"S{i:02}", rank=i + 1)
            for date in dates for i in range(15)
        ])
        self.features = pd.DataFrame([
            dict(formation_date=date, secid=f"S{i:02}", reference_rs_240_60_rank=i / 14)
            for date in dates for i in range(15)
        ])
        self.targets = pd.DataFrame([
            dict(formation_date=date, secid=f"S{i:02}", horizon=h,
                 target_relative_return=(i - 7) / 100, forward_log_return=(i - 7) / 90)
            for date in dates for i in range(15) for h in (5, 20, 60)
        ])

    def test_reproducibility_and_cohort(self):
        _, first = build_baselines(self.panel, self.features, self.targets, draws=3, seed=7)
        _, second = build_baselines(self.panel, self.features, self.targets, draws=3, seed=7)
        self.assertEqual(first.selected_secids.tolist(), second.selected_secids.tolist())
        self.assertTrue((first.candidate_count == 15).all())
        self.assertEqual(len(first), 18)

    def test_rs_order(self):
        selectors, _ = build_baselines(self.panel, self.features, self.targets, draws=1)
        rs = selectors[selectors.baseline == "frozen_rs_240_60_top10"]
        self.assertTrue(rs.selected_secids.iloc[0].startswith('["S14"'))

    def test_batched_output_matches_full_output(self):
        full_selectors, full_randoms = build_baselines(
            self.panel, self.features, self.targets, draws=4, seed=19
        )
        batches = list(iter_baseline_batches(
            self.panel, self.features, self.targets,
            draws=4, seed=19, date_batch_size=1
        ))
        batch_selectors = pd.concat([item[0] for item in batches], ignore_index=True)
        batch_randoms = pd.concat([item[1] for item in batches], ignore_index=True)
        pd.testing.assert_frame_equal(full_selectors, batch_selectors)
        pd.testing.assert_frame_equal(full_randoms, batch_randoms)
        self.assertEqual(batches[-1][2:], (2, 2))


if __name__ == "__main__":
    unittest.main()
