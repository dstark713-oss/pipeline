# scripts/experiments/stock_picking/tests/test_baselines.py
import unittest
import pandas as pd
from scripts.experiments.stock_picking.baselines import build_baselines
class Tests(unittest.TestCase):
 def setUp(self):
  ds=pd.to_datetime(["2024-01-02","2024-01-03"]); self.p=pd.DataFrame([dict(tradedate=d,secid=f"S{i:02}",rank=i+1) for d in ds for i in range(15)]); self.f=pd.DataFrame([dict(formation_date=d,secid=f"S{i:02}",reference_rs_240_60_rank=i/14) for d in ds for i in range(15)]); self.t=pd.DataFrame([dict(formation_date=d,secid=f"S{i:02}",horizon=h,target_relative_return=(i-7)/100,forward_log_return=(i-7)/90) for d in ds for i in range(15) for h in (5,20,60)])
 def test_reproducibility_and_cohort(self):
  _,a=build_baselines(self.p,self.f,self.t,draws=3,seed=7); _,b=build_baselines(self.p,self.f,self.t,draws=3,seed=7); self.assertEqual(a.selected_secids.tolist(),b.selected_secids.tolist()); self.assertTrue((a.candidate_count==15).all()); self.assertEqual(len(a),18)
 def test_rs_order(self):
  s,_=build_baselines(self.p,self.f,self.t,draws=1); r=s[s.baseline=="frozen_rs_240_60_top10"]; self.assertTrue(r.selected_secids.iloc[0].startswith('["S14"'))
if __name__=="__main__": unittest.main()
