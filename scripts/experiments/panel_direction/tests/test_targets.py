import unittest
import numpy as np
import pandas as pd
from scripts.experiments.panel_direction.targets import build_targets

class TargetTests(unittest.TestCase):
    def setUp(self):
        self.calendar=pd.bdate_range("2020-01-01",periods=100)
        self.names=[f"S{i}" for i in range(10)]
        self.prices=pd.DataFrame({s:100*(1.001**np.arange(100)) for s in self.names},index=self.calendar)
        self.membership=pd.DataFrame([{"tradedate":self.calendar[10],"secid":s} for s in self.names])
    def test_positive_fixed_cohort_target(self):
        row=build_targets(self.membership,self.prices,self.calendar,(5,),.8).iloc[0]
        self.assertEqual(int(row.label_up),1)
        self.assertAlmostEqual(row.target_return,1.001**5-1,places=10)
        self.assertEqual(row.cohort_n,10); self.assertEqual(row.valid_n,10)
    def test_coverage_gate(self):
        self.prices.loc[self.calendar[15],self.names[:3]]=np.nan
        row=build_targets(self.membership,self.prices,self.calendar,(5,),.8).iloc[0]
        self.assertEqual(row.valid_n,7); self.assertTrue(np.isnan(row.target_return))
    def test_valid_subset_is_not_imputed(self):
        self.prices.loc[self.calendar[15],self.names[:2]]=np.nan
        row=build_targets(self.membership,self.prices,self.calendar,(5,),.8).iloc[0]
        self.assertEqual(row.valid_n,8); self.assertAlmostEqual(row.coverage,.8)
        self.assertTrue(np.isfinite(row.target_return))

if __name__=="__main__": unittest.main()
