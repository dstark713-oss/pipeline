from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from scripts.global_macro_research.h6.shared_state.data import TARGET_IDS
from scripts.global_macro_research.h6.shared_state.hmm_inference import build_hmm_confirmatory_tests


class HMMInferenceTests(unittest.TestCase):
    def _frame(self,k):
        rng=np.random.default_rng(2026+k)
        n=420
        frame=pd.DataFrame({"fold_id":"2020-01","decision_index":np.arange(n),
                            "decision_date":pd.date_range("2020-01-01",periods=n).astype(str),
                            "k":k})
        states=("high",) if k==2 else ("mid","high")
        for iid in TARGET_IDS:
            for state in states:
                frame[f"src__{iid}__K{k}__w_{state}"]=rng.uniform(0.05,0.95,n)
            for h in (5,20):
                frame[f"{iid}__H{h}"]=rng.normal(size=n)
        posterior=rng.uniform(0.1,0.9,n)
        frame["hmm__posterior_state_0"]=posterior
        if k==3:
            frame["hmm__posterior_state_1"]=(1-posterior)*0.55
            # The omitted third state is implicit; inference uses only K-1 coordinates.
        return frame

    def test_exact_40_hypotheses_per_branch_and_hmm_only_restriction(self):
        for k in (2,3):
            frame=self._frame(k)
            baselines={( "2020-01",k,iid,h):0.0 for iid in TARGET_IDS for h in (5,20)}
            result=build_hmm_confirmatory_tests(frame,baselines,"HMM-A")
            self.assertEqual(len(result),40)
            self.assertEqual(result.test_id.nunique(),40)
            self.assertTrue((result.degrees_of_freedom==k-1).all())
            tested=result[result.status=="TESTED"]
            self.assertEqual(len(tested),40)
            for coordinates in tested.tested_coordinates:
                self.assertEqual(len(coordinates),k-1)
            for controls in tested.control_coordinates:
                self.assertEqual(len(controls),len(TARGET_IDS)*(1 if k==2 else 2))

    def test_rejects_unknown_branch(self):
        with self.assertRaises(ValueError):
            build_hmm_confirmatory_tests(pd.DataFrame(),{}, "HMM-C")


if __name__=="__main__":
    unittest.main()
