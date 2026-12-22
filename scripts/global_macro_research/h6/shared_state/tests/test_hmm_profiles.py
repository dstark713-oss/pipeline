from __future__ import annotations

import unittest
import numpy as np

from scripts.global_macro_research.h6.shared_state.hmm_profiles import kish_ess, ESS_MINIMUM, MIN_SUPPORTED_PERIODS


class HMMProfileTests(unittest.TestCase):
    def test_kish_ess_exact_sixty_boundary(self):
        self.assertAlmostEqual(kish_ess(np.ones(60)),60.0)
        self.assertTrue(kish_ess(np.ones(60))>=ESS_MINIMUM)
        self.assertLess(kish_ess(np.ones(59)),ESS_MINIMUM)

    def test_support_requires_three_of_four_periods(self):
        passed=np.array([True,True,True,False])
        self.assertEqual(int(passed.sum()),MIN_SUPPORTED_PERIODS)
        self.assertTrue(passed.sum()>=MIN_SUPPORTED_PERIODS)
        self.assertFalse(np.array([True,True,False,False]).sum()>=MIN_SUPPORTED_PERIODS)


if __name__=="__main__":
    unittest.main()
