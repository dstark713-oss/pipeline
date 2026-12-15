import unittest
import numpy as np
import pandas as pd

from scripts.global_macro_research.stage2_batch3_relative_reaction import (
    trailing_sum, forward_target, ols_predict, holm, walk_forward,
)


def series(dates, closes, segments=None):
    dates=pd.to_datetime(dates)
    closes=np.asarray(closes,float)
    seg=np.asarray(segments if segments is not None else [0]*len(dates),int)
    r=np.full(len(closes),np.nan)
    for i in range(1,len(closes)):
        if seg[i]==seg[i-1]:
            r[i]=np.log(closes[i]/closes[i-1])
    return {"dates":dates,"close":closes,"segments":seg,"returns":r}


class Batch3Tests(unittest.TestCase):
    def test_trailing_is_strictly_prior_and_fixed_window(self):
        s=series(["2024-01-01","2024-01-02","2024-01-03","2024-01-04"],[100,101,102,103])
        self.assertAlmostEqual(trailing_sum(s,"2024-01-04",2),np.log(102/100))
        self.assertTrue(np.isnan(trailing_sum(s,"2024-01-03",2)))

    def test_trailing_rejects_segment_break(self):
        s=series(["2024-01-01","2024-01-02","2024-01-03"],[100,101,102],[0,1,1])
        self.assertTrue(np.isnan(trailing_sum(s,"2024-01-04",2)))

    def test_forward_target_starts_after_decision_and_continuity_required(self):
        s=series(["2024-01-01","2024-01-02","2024-01-03","2024-01-04"],[100,101,102,103])
        value,end=forward_target(s,"2024-01-02",2)
        self.assertAlmostEqual(value,np.log(102/100))
        self.assertEqual(end,"2024-01-03")

    def test_forward_target_rejects_segment_transition(self):
        s=series(["2024-01-01","2024-01-02","2024-01-03","2024-01-04"],[100,101,102,103],[0,0,1,1])
        value,_=forward_target(s,"2024-01-01",2)
        self.assertTrue(np.isnan(value))

    def test_ols_recovers_linear_relation(self):
        x=np.arange(20,dtype=float).reshape(-1,1)
        y=2+3*x[:,0]
        p=ols_predict(x,y,x[:3])
        np.testing.assert_allclose(p,y[:3],atol=1e-10)

    def test_holm_monotone_adjustment(self):
        adjusted=holm([.01,.04,.03])
        self.assertEqual(adjusted,[.03,.06,.06])

    def test_walk_forward_purges_overlapping_labels(self):
        dates=pd.date_range("2018-01-01",periods=1000,freq="D")
        p=pd.DataFrame({"decision_date":dates.strftime("%Y-%m-%d"),
            "target_end_h5":(dates+pd.Timedelta(days=5)).strftime("%Y-%m-%d"),
            "target_end_h20":(dates+pd.Timedelta(days=20)).strftime("%Y-%m-%d"),
            "target_h5":np.sin(np.arange(1000)/20),"target_h20":np.sin(np.arange(1000)/20),
            "own_return_1":np.random.default_rng(1).normal(size=1000),
            "own_return_5":np.random.default_rng(2).normal(size=1000),
            "own_return_20":np.random.default_rng(3).normal(size=1000),
            "source_return_1":np.random.default_rng(4).normal(size=1000),
            "source_return_5":np.random.default_rng(5).normal(size=1000)})
        pred,folds=walk_forward(p,min_train=100)
        self.assertFalse(pred.empty)
        for f in folds[folds.status.eq("FITTED")].itertuples():
            self.assertLess(pd.Timestamp(f.train_max_target_end),pd.Timestamp(f.fold_month+"-01"))


if __name__=="__main__":
    unittest.main()
