import unittest
import numpy as np
import pandas as pd
from author_toys.macro_regime_hmm.macro_regime_hmm import build_corr_cache, corr_from_cache, exact_corr, filter_probs, fit_hmm, mom, vol

class TestMacroRegimeHMM(unittest.TestCase):
    def series(self, closes, dates=None, seg=None):
        n=len(closes); dates=pd.DatetimeIndex(dates if dates is not None else pd.date_range("2020-01-01",periods=n))
        seg=np.asarray(seg if seg is not None else [0]*n)
        intervals={(dates[i-1],dates[i]):float(np.log(closes[i]/closes[i-1])) for i in range(1,n) if seg[i]==seg[i-1]}
        return {"dates":dates,"close":np.asarray(closes,float),"segments":seg,"intervals":intervals,"n":n}
    def test_prior_only_momentum_volatility(self):
        s=self.series([100,101,102,103,104,105]); d=pd.Timestamp("2020-01-07")
        self.assertAlmostEqual(mom(s,d,3),np.log(105/102)); self.assertTrue(np.isfinite(vol(s,d,3)))
    def test_continuity_break_invalidates_feature(self):
        s=self.series([100,101,102,103,104],seg=[0,0,1,1,1]); d=pd.Timestamp("2020-01-06")
        self.assertTrue(np.isnan(mom(s,d,3))); self.assertTrue(np.isnan(vol(s,d,3)))
    def test_exact_interval_join_not_date_join(self):
        dates=pd.date_range("2020-01-01",periods=5)
        a=self.series([100,101,100,102,103],dates); b=self.series([200,202,200,204,206],dates)
        self.assertAlmostEqual(exact_corr(a,b,pd.Timestamp("2020-01-06"),3),1.0)
        cached=build_corr_cache(a,b)
        self.assertAlmostEqual(corr_from_cache(cached,pd.Timestamp("2020-01-06"),3),1.0)
        # Shift far enough that no exact (start,end) interval can overlap.
        shifted=self.series([200,202,200,204,206],dates+pd.Timedelta(days=10))
        self.assertTrue(np.isnan(exact_corr(a,shifted,pd.Timestamp("2020-01-06"),3)))
    def test_filter_is_causal(self):
        rng=np.random.default_rng(7); x=np.r_[rng.normal(-1,.3,(150,2)),rng.normal(1,.3,(150,2))]
        m=fit_hmm(x[:220],2,29); p,_=filter_probs(x,m); changed=x.copy(); changed[250:]+=100
        pc,_=filter_probs(changed,m)
        self.assertTrue(np.allclose(p.sum(1),1)); self.assertTrue(np.allclose(p[:250],pc[:250]))
    def test_k1_baseline_has_one_state(self):
        x=np.random.default_rng(9).normal(size=(100,3)); m=fit_hmm(x,1,29); p,_=filter_probs(x,m)
        self.assertEqual(m["A"].shape,(1,1)); self.assertTrue(np.allclose(p,1))
if __name__=="__main__": unittest.main()
