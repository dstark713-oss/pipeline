import importlib.util
import unittest
from pathlib import Path
import numpy as np
import pandas as pd

P=Path(__file__).resolve().parents[1]/"01_rs_selector_falsification.py"
S=importlib.util.spec_from_file_location("rs_selector",P)
m=importlib.util.module_from_spec(S); S.loader.exec_module(m)

class TestRSSelector(unittest.TestCase):
 def test_future_window_excludes_t(self):
  ix=pd.date_range("2020-01-01",periods=5,freq="B")
  x=pd.DataFrame({"A":[1.,2.,3.,4.,5.]},index=ix)
  y=m.future_sum(x,2)
  self.assertEqual(y.iloc[0,0],5.)
  self.assertEqual(y.iloc[1,0],7.)
  self.assertEqual(y.iloc[2,0],9.)
  self.assertTrue(np.isnan(y.iloc[-2,0]))
  self.assertTrue(np.isnan(y.iloc[-1,0]))
 def test_ties_use_secid(self):
  names=np.array(["ZZZ","AAA","BBB","CCC"]); scores=np.array([1.,1.,1.,0.])
  top,bottom=m.select_top_bottom(scores,names,k=2)
  self.assertEqual(names[top].tolist(),["AAA","BBB"])
  self.assertEqual(names[bottom].tolist(),["CCC","AAA"])
 def test_exact_random_expectation(self):
  y=np.arange(1.,21.)
  mean,se,lo,hi,cov,method=m.random_benchmark(y,1000,np.random.default_rng(1))
  self.assertEqual(mean,10.5); self.assertGreater(se,0.); self.assertEqual(cov,1.)
  self.assertEqual(method,"exact_finite_population")
 def test_missing_values_stay_missing(self):
  y=np.r_[np.arange(1.,20.),np.nan]
  mean,se,lo,hi,cov,method=m.random_benchmark(y,1000,np.random.default_rng(2))
  self.assertTrue(np.isfinite(mean)); self.assertLess(cov,1.); self.assertIn("monte_carlo",method)
 def test_bootstrap_retains_calendar_gaps(self):
  x=np.array([.1,np.nan,.2]*50)
  lo,hi=m.bootstrap_ci(x,100,7)
  self.assertTrue(np.isfinite(lo)); self.assertLessEqual(lo,hi)


 def test_hac_missing_pairs_use_valid_sample_normalization(self):
  # 32 valid observations, so the test reaches the HAC calculation rather
  # than the function's intentional minimum-sample guard (n < 30).
  x=np.tile(np.array([1.0,np.nan,2.0,3.0,np.nan,4.0]),8)
  result=m.hac(x,lag=1)
  # Mean=2.5; centered observed values are -1.5,-0.5,0.5,1.5.
  # Across 8 repeated blocks there are 15 valid adjacent pairs:
  # 8*(-0.25) within blocks and 7*(-2.25) across block boundaries.
  # LRV = 1.25 + 2*(1/2)*(-17.75/32); Var(mean)=LRV/32.
  lrv=1.25-17.75/32.0
  expected=np.sqrt(lrv/32.0)
  self.assertEqual(result["n"],32)
  self.assertAlmostEqual(result["mean"],2.5)
  self.assertAlmostEqual(result["se"],expected,places=12)

 def test_hac_bandwidth_changes_with_dependence_window(self):
  rng=np.random.default_rng(42)
  innovations=rng.normal(size=1200)
  x=np.zeros(1200)
  for i in range(1,len(x)):
   x[i]=0.7*x[i-1]+innovations[i]
  short=m.hac(x,lag=5)
  long=m.hac(x,lag=299)
  self.assertEqual(short["n"],len(x))
  self.assertEqual(long["n"],len(x))
  self.assertNotAlmostEqual(short["se"],long["se"],places=5)

 def test_rs_summary_uses_300_session_primary_and_nonoverlap_lag4(self):
  dates=pd.bdate_range("2005-01-03",periods=1200)
  values=np.sin(np.arange(len(dates))/17.0)*0.01+0.002
  daily=pd.DataFrame({"tradedate":dates,"rs_advantage":values,"n_signal":30,
                      "selected_coverage":1.0,"random_expected_coverage":1.0})
  daily.loc[::13,"rs_advantage"]=np.nan
  primary,nonoverlap,periods,cov,attr,inference=m.summarize(daily,pd.DataFrame(),100)
  self.assertEqual(primary.iloc[0]["hac_lag"],300-1)
  self.assertEqual(primary.iloc[0]["bootstrap_block_length"],300)
  self.assertEqual(nonoverlap.iloc[0]["hac_lag"],4)
  self.assertIn(299,inference.loc[inference.series=="full_daily","hac_lag"].dropna().astype(int).tolist())
  self.assertIn(300,inference.loc[inference.series=="full_daily_bootstrap","block_length"].dropna().astype(int).tolist())

if __name__=="__main__": unittest.main()
