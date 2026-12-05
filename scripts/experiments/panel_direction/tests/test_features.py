import unittest
import numpy as np
import pandas as pd
from scripts.experiments.panel_direction.features import build_features, _rho60, _cohort_return
from scripts.experiments.panel_direction.config import ALL_FEATURES

class FeatureTests(unittest.TestCase):
    def setUp(self):
        self.dates=pd.bdate_range("2020-01-01",periods=400)
        self.names=[f"S{i:02d}" for i in range(12)]
        rng=np.random.default_rng(42); r=rng.normal(.0003,.01,size=(400,12))
        self.returns=pd.DataFrame(r,index=self.dates,columns=self.names)
        self.prices=100*np.exp(self.returns.cumsum())
        self.membership=pd.DataFrame([{"tradedate":d,"secid":s} for d in self.dates[250:] for s in self.names])
    def test_one_row_per_date_and_all_features(self):
        f=build_features(self.membership,self.prices,self.returns)
        self.assertEqual(len(f),len(self.dates[250:])); self.assertEqual(f.date.nunique(),len(f))
        self.assertTrue(set(ALL_FEATURES).issubset(f.columns))
    def test_recent_return_block_uses_forward_price_ratio(self):
        names=self.names
        expected=(self.prices.iloc[260][names]/self.prices.iloc[255][names]-1).mean()
        actual=_cohort_return(self.prices,names,260,0,5)
        self.assertAlmostEqual(actual,float(expected),places=12)
    def test_no_future_information(self):
        base=build_features(self.membership,self.prices,self.returns)
        p=self.prices.copy(); r=self.returns.copy()
        p.iloc[300:]*=5; r.iloc[301:]+=.2
        altered=build_features(self.membership,p,r)
        cols=list(ALL_FEATURES)
        pd.testing.assert_series_equal(base.loc[base.date.eq(self.dates[280]),cols].iloc[0],
          altered.loc[altered.date.eq(self.dates[280]),cols].iloc[0],check_names=False)
    def test_rho_estimator_known_common_factor(self):
        rng=np.random.default_rng(7); common=rng.normal(size=60)
        x=np.column_stack([common+rng.normal(scale=.05,size=60) for _ in range(8)])
        frame=pd.DataFrame(x,index=pd.bdate_range("2020-01-01",periods=60),
                           columns=[f"S{i}" for i in range(8)])
        estimate=_rho60(frame,list(frame.columns),59)
        self.assertGreater(estimate,.95)

if __name__=="__main__": unittest.main()
