from __future__ import annotations

import unittest
import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.eda_states_profiles import (
    kish_ess, aggregate_source_state_support,
)


class EDAStatesProfileTests(unittest.TestCase):
    def test_exact_ess_60_passes_threshold(self):
        weights = np.ones(60)
        self.assertEqual(kish_ess(weights), 60.0)
        self.assertGreaterEqual(kish_ess(weights), 60.0)

    def test_kish_ess_uses_soft_weights_not_raw_count(self):
        weights = np.asarray([1.0, .5, .25, .125])
        expected = weights.sum() ** 2 / np.dot(weights, weights)
        self.assertAlmostEqual(kish_ess(weights), expected)
        self.assertLess(kish_ess(weights), len(weights))

    def test_complete_support_requires_every_source_state_in_three_periods(self):
        rows = []
        for source in ('A', 'B'):
            for state in ('low', 'high'):
                for period in ('pre_2020', '2020_2021', '2022_2023', '2024_onward'):
                    rows.append({'source_instrument_id': source, 'source_state': state,
                                 'period': period, 'period_support_pass': not (source == 'B' and state == 'high' and period == '2024_onward')})
        result = aggregate_source_state_support(pd.DataFrame(rows), expected_states=4)
        self.assertEqual(result['supported_states'], 4)
        self.assertTrue(result['aggregate_support_pass'])

    def test_one_source_state_failing_two_periods_fails_complete_support(self):
        rows = []
        for source in ('A', 'B'):
            for state in ('low', 'high'):
                for period in ('pre_2020', '2020_2021', '2022_2023', '2024_onward'):
                    passed = not (source == 'B' and state == 'high' and period in ('2020_2021', '2022_2023'))
                    rows.append({'source_instrument_id': source, 'source_state': state,
                                 'period': period, 'period_support_pass': passed})
        result = aggregate_source_state_support(pd.DataFrame(rows), expected_states=4)
        self.assertEqual(result['supported_states'], 3)
        self.assertFalse(result['aggregate_support_pass'])

if __name__ == "__main__":
    unittest.main()
