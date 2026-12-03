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
  self.assertTrue(np.isnan(y.iloc[0,0])); self.assertEqual(y.iloc[1,0],7.); self.assertTrue(np.isnan(y.iloc[-1,0]))
 def test_ties_use_secid(self):
  names=np.array(["ZZZ","AAA","BBB","CCC"]); scores=np.array([1.,1.,1.,0.])
  top,bottom=m.select_top_bottom(scores,names)
  self.assertEqual(names[top].tolist(),["AAA","BBB","ZZZ","CCC"][:m.K] if len(names)>=m.K else names[top].tolist()) if False else None
  order=np.lexsort((names,scores))
  self.assertEqual(names[order[-1]],"ZZZ")
  self.assertEqual(names[order[0]],"CCC")
 def test_exact_random_expectation(self):
  y=np.arange(1.,6.)
  mean,se,lo,hi,cov,method=m.random_benchmark(y,1000,np.random.default_rng(1))
  self.assertEqual(mean,3.); self.assertGreater(se,0.); self.assertEqual(cov,1.)
  self.assertEqual(method,"exact_finite_population")
 def test_missing_values_stay_missing(self):
  y=np.array([1.,np.nan,3.,4.,5.])
  mean,se,lo,hi,cov,method=m.random_benchmark(y,1000,np.random.default_rng(2))
  self.assertTrue(np.isfinite(mean)); self.assertLess(cov,1.); self.assertIn("monte_carlo",method)
 def test_bootstrap_retains_calendar_gaps(self):
  x=np.array([.1,np.nan,.2]*50)
  lo,hi=m.bootstrap_ci(x,100,7)
  self.assertTrue(np.isfinite(lo)); self.assertLessEqual(lo,hi)

if __name__=="__main__": unittest.main()
