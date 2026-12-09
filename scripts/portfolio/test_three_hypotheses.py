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
        c.execute("CREATE TABLE observations (observation_date TEXT, continuity_segment INTEGER, close_return_from_prev_observation REAL, yield_change_bps_from_prev_observation REAL, instrument_id TEXT, status TEXT)")
        c.executemany("INSERT INTO observations VALUES (?,?,?,?,?,?)",[
          ("2020-01-01",0,.01,None,"BTCUSDT_SPOT","USABLE"),
          ("2020-01-02",0,.02,None,"BTCUSDT_SPOT","USABLE"),
          ("2020-01-03",1,.03,None,"BTCUSDT_SPOT","USABLE")])
        out=obs_lags(c,pd.DatetimeIndex(["2020-01-02","2020-01-03","2020-01-04"]),"BTCUSDT_SPOT","return",2)
        self.assertAlmostEqual(out.iloc[0]["BTCUSDT_SPOT_L1"],.01)
        self.assertAlmostEqual(out.iloc[1]["BTCUSDT_SPOT_L1"],.02)
        self.assertAlmostEqual(out.iloc[2]["BTCUSDT_SPOT_L1"],.03)
        self.assertTrue(np.isnan(out.iloc[2]["BTCUSDT_SPOT_L2"]))
        c.close()
if __name__=="__main__":unittest.main()
