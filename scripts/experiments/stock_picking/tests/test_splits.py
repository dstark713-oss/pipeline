# scripts/experiments/stock_picking/tests/test_splits.py
import unittest
import pandas as pd
from scripts.experiments.stock_picking.splits import build_temporal_splits
class Tests(unittest.TestCase):
 def test_boundaries(self):
  m,w=build_temporal_splits(pd.bdate_range("2020-01-01",periods=100)); self.assertEqual(m.iloc[49].block,"history_0_50"); self.assertEqual(m.iloc[50].block,"oos_50_60"); self.assertEqual(m.iloc[90].block,"lockbox_90_100"); self.assertEqual(len(w),15)
 def test_horizon_purge(self):
  _,w=build_temporal_splits(pd.bdate_range("2020-01-01",periods=1000)); x=w[w.fold_id=="wf1"].set_index("horizon"); self.assertGreater(x.loc[5,"train_eligible_dates"],x.loc[60,"train_eligible_dates"])
 def test_short(self):
  with self.assertRaises(ValueError): build_temporal_splits(pd.bdate_range("2020-01-01",periods=10))
if __name__=="__main__": unittest.main()
