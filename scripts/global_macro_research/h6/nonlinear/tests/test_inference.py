from __future__ import annotations

import unittest
import numpy as np
import pandas as pd

from ..common.inference_core import hac_mean_test, apply_fixed_holm
from ..common.feature_registry import build_registry
from ..tree.model import fit_predict as fit_tree
from ..boosting.model import fit_predict as fit_boosting


class NonlinearTests(unittest.TestCase):
    def test_registry_has_twelve_features_per_target(self):
        registry=build_registry()
        counts=registry.groupby("instrument_id").size()
        self.assertEqual(len(counts),10)
        self.assertTrue((counts==12).all())

    def test_hac_positive_effect(self):
        result=hac_mean_test(np.linspace(0.1,1.0,100),4)
        self.assertGreater(result["mean_effect"],0)
        self.assertEqual(result["status"],"OK")

    def test_hac_insufficient_support_returns_p_one(self):
        result=hac_mean_test([0.1,0.2],4)
        self.assertEqual(result["p_value"],1.0)
        self.assertEqual(result["status"],"INSUFFICIENT_SUPPORT")

    def test_holm_keeps_fixed_family_and_monotonicity(self):
        p=np.ones(124)
        p[:3]=[0.001,0.02,0.5]
        out=apply_fixed_holm(pd.DataFrame({"p_value":p}))
        ordered=np.argsort(p)
        self.assertTrue(np.all(np.diff(out.p_holm.to_numpy()[ordered])>=-1e-12))
        self.assertEqual(len(out),124)
        self.assertEqual(out.p_holm.iloc[0],0.124)

    def test_tree_probability_alignment(self):
        x=np.arange(240,dtype=float).reshape(120,2)
        y=np.tile([0,1],60)
        probs,_=fit_tree(x,y,x[:8],2)
        self.assertEqual(probs.shape,(8,2))
        np.testing.assert_allclose(probs.sum(axis=1),1.0)

    def test_boosting_probability_alignment(self):
        x=np.arange(240,dtype=float).reshape(120,2)
        y=np.tile([0,1],60)
        probs,_=fit_boosting(x,y,x[:8],2)
        self.assertEqual(probs.shape,(8,2))
        np.testing.assert_allclose(probs.sum(axis=1),1.0)


if __name__=="__main__":
    unittest.main()
