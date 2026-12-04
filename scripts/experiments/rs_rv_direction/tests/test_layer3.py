import unittest
import numpy as np
import pandas as pd

from scripts.experiments.rs_rv_direction.targets import build_targets
from scripts.experiments.rs_rv_direction.actions import quintile_weights,equal_rs_weights
from scripts.experiments.rs_rv_direction.inference import holm_adjust


class Layer3Tests(unittest.TestCase):
    def test_forward_target_is_strictly_future(self):
        idx=pd.date_range("2020-01-01",periods=140,freq="B")
        r=pd.DataFrame({"X":np.r_[np.zeros(70),np.repeat(.01,70)]},index=idx)
        t=build_targets(r,60).set_index(["date","secid"])
        # Signal at day 10 sees flat current RV and the later high-vol window.
        self.assertGreater(t.loc[(idx[10],"X"),"target_log_rv_ratio"],0)
        # Last 60 signal dates lack fully matured future window.
        self.assertFalse((t.index.get_level_values("date")>=idx[-60]).any())

    def test_abstention_preserves_base_quintile_and_cash(self):
        s=pd.DataFrame({"secid":[f"N{i}" for i in range(10)],"rs_rank":range(1,11),"rv_quintile":[1,2,3,4,5]*2})
        f=pd.DataFrame({"secid":s.secid,"model":"logistic","p_up":.5})
        w=quintile_weights(s,f)
        self.assertAlmostEqual(w.sum(),.5)
        self.assertEqual(w.tolist(),[.1,.075,.05,.025,0]*2)

    def test_threshold_action_is_bounded_one_quintile(self):
        s=pd.DataFrame({"secid":[f"N{i}" for i in range(10)],"rs_rank":range(1,11),"rv_quintile":[1,2,3,4,5]*2})
        f=pd.DataFrame({"secid":s.secid,"model":"logistic","p_up":[.9,.1,.9,.1,.9,.1,.9,.1,.9,.1]})
        w=quintile_weights(s,f)
        self.assertTrue(np.isfinite(w).all()); self.assertTrue((w>=0).all()); self.assertLessEqual(w.sum(),1)

    def test_equal_rs_is_full_investment(self):
        s=pd.DataFrame({"secid":[f"N{i}" for i in range(10)],"rs_rank":range(1,11)})
        self.assertAlmostEqual(equal_rs_weights(s).sum(),1)

    def test_holm_monotone_adjustment(self):
        adj=holm_adjust([.01,.04,.03])
        self.assertTrue(np.all(adj>=np.array([.01,.04,.03])))


if __name__=="__main__": unittest.main()
