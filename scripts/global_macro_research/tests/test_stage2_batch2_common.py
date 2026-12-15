from __future__ import annotations

import unittest
import numpy as np
import pandas as pd

from scripts.global_macro_research.stage2_batch2_common import (
    common_returns, forward_target, ols_predict, bootstrap
)


class Batch2CommonTests(unittest.TestCase):
    def series(self, dates, closes, segments=None):
        n=len(dates)
        return {"dates":pd.to_datetime(dates), "close":np.asarray(closes,float),
                "segments":np.asarray(segments if segments is not None else [1]*n,int),
                "returns":np.r_[np.nan,np.diff(np.log(np.asarray(closes,float)))]}

    def test_common_calendar_uses_matching_dates_not_row_positions(self):
        a=self.series(["2020-01-01","2020-01-02","2020-01-04"],[100,110,121])
        b=self.series(["2020-01-01","2020-01-03","2020-01-04"],[50,55,60.5])
        x=common_returns(a,b)
        self.assertEqual(list(x.date.dt.strftime("%Y-%m-%d")),["2020-01-01","2020-01-04"])
        self.assertAlmostEqual(x.return_a.iloc[1],np.log(1.21))
        self.assertAlmostEqual(x.return_b.iloc[1],np.log(1.21))

    def test_common_calendar_break_invalidates_return(self):
        a=self.series(["2020-01-01","2020-01-02"],[100,110],[1,2])
        b=self.series(["2020-01-01","2020-01-02"],[50,55],[1,1])
        x=common_returns(a,b)
        self.assertTrue(np.isnan(x.return_a.iloc[1]))
        self.assertTrue(np.isnan(x.return_b.iloc[1]))

    def test_forward_target_is_strictly_after_decision(self):
        s=self.series(["2020-01-01","2020-01-02","2020-01-03","2020-01-04"],[100,101,103,106])
        value,end=forward_target(s,"2020-01-02",2)
        self.assertEqual(end,"2020-01-04")
        # H2 contains Jan 3 and Jan 4 returns; Jan 2 is already known.
        self.assertAlmostEqual(value,np.log(106/101))
        one_day_value,one_day_end=forward_target(s,"2020-01-02",1)
        self.assertEqual(one_day_end,"2020-01-03")
        self.assertAlmostEqual(one_day_value,np.log(103/101))

    def test_forward_target_rejects_missing_future_observation(self):
        s=self.series(["2020-01-01","2020-01-02","2020-01-04"],[100,101,106])
        value,end=forward_target(s,"2020-01-02",2)
        self.assertTrue(np.isnan(value))
        self.assertIsNone(end)

    def test_forward_target_rejects_continuity_break(self):
        s=self.series(["2020-01-01","2020-01-02","2020-01-03"],[100,101,103],[1,1,2])
        value,end=forward_target(s,"2020-01-01",2)
        self.assertTrue(np.isnan(value))
        self.assertIsNone(end)

    def test_ols_recovers_linear_relation(self):
        x=np.arange(20,dtype=float).reshape(-1,1)
        y=2+3*x[:,0]
        pred=ols_predict(x,y,np.array([[21.0]]))
        self.assertAlmostEqual(float(pred[0]),65.0,places=8)

    def test_bootstrap_preserves_nan_gaps_in_timeline(self):
        x=np.full(200,np.nan)
        x[[0,1,80,81,160,161]]=1.0
        result=bootstrap(x,repetitions=100,block=10,seed=7)
        self.assertEqual(result["n"],6)
        self.assertEqual(result["mean_gain_mse"],1.0)


if __name__=="__main__":
    unittest.main()
