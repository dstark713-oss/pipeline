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
        if k==2:
            frame["hmm__posterior_state_0"]=rng.uniform(0.1,0.9,n)
        else:
            # Draw valid three-state posterior vectors. The two retained
            # coordinates must vary independently; a deterministic affine
            # relation would make the HMM-only Wald design rank deficient.
            posterior=rng.dirichlet(np.ones(3),size=n)
            frame["hmm__posterior_state_0"]=posterior[:,0]
            frame["hmm__posterior_state_1"]=posterior[:,1]
            # The omitted third state is implicit; inference uses only K-1 coordinates.
        return frame

    def test_exact_40_hypotheses_per_branch_and_hmm_only_restriction(self):
        frame=pd.concat([self._frame(2),self._frame(3)],ignore_index=True,sort=False)
        baselines={( "2020-01",k,iid,h):0.0 for k in (2,3) for iid in TARGET_IDS for h in (5,20)}
        result=build_hmm_confirmatory_tests(frame,baselines,"HMM-A")
        self.assertEqual(len(result),40)
        self.assertEqual(result.test_id.nunique(),40)
        self.assertTrue((result[result.k==2].degrees_of_freedom==1).all())
        self.assertTrue((result[result.k==3].degrees_of_freedom==2).all())
        self.assertTrue((result[result.horizon==5].hac_lag==4).all())
        self.assertTrue((result[result.horizon==20].hac_lag==19).all())
        tested=result[result.status=="TESTED"]
        self.assertEqual(len(tested),40)
        for row in tested.to_dict("records"):
            self.assertEqual(len(row["tested_coordinates"]),row["k"]-1)
            self.assertEqual(len(row["control_coordinates"]),len(TARGET_IDS)*(1 if row["k"]==2 else 2))

    def test_rejects_unknown_branch(self):
        with self.assertRaises(ValueError):
            build_hmm_confirmatory_tests(pd.DataFrame(),{}, "HMM-C")


if __name__=="__main__":
    unittest.main()
