import sqlite3, unittest
import numpy as np, pandas as pd
from scripts.portfolio.run_three_hypotheses import nw, boot, mdd, obs_lags, portfolio_exposure

class ThreeHypothesisTests(unittest.TestCase):
    def test_hac_mean(self):
        x=np.array([.01,-.02,.03,.02,-.01,.04])
        self.assertAlmostEqual(nw(x)["mean"],float(x.mean()))
    def test_bootstrap_reproducible(self):
        x=np.arange(100,dtype=float)/1000
        self.assertEqual(boot(x,123),boot(x,123))
    def test_exposure_matches_vectorized_h4_kept_names(self):
        np.testing.assert_allclose(portfolio_exposure(np.array([10, 8, 5, 0])),[1.0,.8,.5,0.0])

    def test_drawdown(self):
        self.assertAlmostEqual(mdd(np.array([.1,-.2,.05])),-.2)
    def test_lags_strictly_prior_and_segment_safe(self):
        c=sqlite3.connect(":memory:")
        c.execute("CREATE TABLE decision_points (decision_date TEXT PRIMARY KEY)")
        c.execute("""CREATE TABLE features (
          decision_date TEXT, instrument_id TEXT, source_observation_date TEXT,
          feature_change_start_date TEXT, feature_return REAL,
          feature_yield_change_bps REAL)""")
        c.executemany("INSERT INTO features VALUES (?,?,?,?,?,?)",[
          ("2020-01-02","BTCUSDT_SPOT","2020-01-01",None,None,None),
          ("2020-01-03","BTCUSDT_SPOT","2020-01-02","2020-01-01",.01,None),
          ("2020-01-04","BTCUSDT_SPOT","2020-01-03","2020-01-02",.02,None),
          ("2020-01-05","BTCUSDT_SPOT","2020-01-04","2020-01-03",.03,None),
          ("2020-01-06","BTCUSDT_SPOT","2020-01-05",None,None,None),
          ("2020-01-07","BTCUSDT_SPOT","2020-01-06","2020-01-05",.04,None)])
        out=obs_lags(c,pd.DatetimeIndex(["2020-01-02","2020-01-03","2020-01-04","2020-01-05","2020-01-08"]),"BTCUSDT_SPOT","return",3)
        self.assertTrue(np.isnan(out.iloc[0]["BTCUSDT_SPOT_L1"]))
        self.assertAlmostEqual(out.iloc[1]["BTCUSDT_SPOT_L1"],.01)
        self.assertAlmostEqual(out.iloc[2]["BTCUSDT_SPOT_L1"],.02)
        self.assertAlmostEqual(out.iloc[3]["BTCUSDT_SPOT_L1"],.03)
        self.assertAlmostEqual(out.iloc[3]["BTCUSDT_SPOT_L2"],.02)
        self.assertAlmostEqual(out.iloc[4]["BTCUSDT_SPOT_L1"],.04)
        self.assertTrue(np.isnan(out.iloc[4]["BTCUSDT_SPOT_L2"]))
        self.assertTrue(np.isnan(out.iloc[4]["BTCUSDT_SPOT_L3"]))
        c.close()
if __name__=="__main__":unittest.main()
