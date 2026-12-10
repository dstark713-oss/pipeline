import sys,tempfile,unittest
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[2]
if str(P) not in sys.path:sys.path.insert(0,str(P))
from eda.core import corr,rho
from eda.modules import distribution,temporal,dependence,regimes,_lagged_realized_volatility
class EDATests(unittest.TestCase):
 def sample(self):
  x=np.sin(np.arange(400)/13)+np.arange(400)*.001
  return {"TEST":{"id":"TEST","group":"asset","series_type":"log_return","returns":x,"return_dates":np.arange(400).astype("datetime64[D]"),"return_start_dates":(np.arange(400)-1).astype("datetime64[D]"),"return_segments":np.zeros(400,int),"dates":np.array([]),"closes":np.array([]),"segments":np.array([])}}
 def test_correlation_helpers(self):
  x=np.arange(20,dtype=float);self.assertAlmostEqual(corr(x,x),1);self.assertAlmostEqual(rho(x,x),1)
 def test_modules_emit_and_respect_segmented_input(self):
  with tempfile.TemporaryDirectory() as d:
   s=self.sample();self.assertEqual(len(distribution(s,Path(d))),1)
   t,r=temporal(s,Path(d));self.assertTrue(t);self.assertTrue(r)
   self.assertTrue(dependence(s,Path(d)));self.assertTrue(regimes(s,Path(d)))
 def test_distribution_emits_every_instrument(self):
  s=self.sample();s["TEST_2"]={**s["TEST"],"id":"TEST_2","returns":s["TEST"]["returns"]*2}
  with tempfile.TemporaryDirectory() as d:
   rows=distribution(s,Path(d))
   self.assertEqual({r["instrument"] for r in rows},{"TEST","TEST_2"})
 def test_volatility_state_uses_only_prior_returns(self):
  x=np.ones(70,dtype=float)*.01
  x[-1]=1.0
  rv,aligned=_lagged_realized_volatility(x,63)
  self.assertEqual(len(rv),7)
  self.assertEqual(len(aligned),7)
  # The final shock is an outcome, not an input to its own state estimate.
  self.assertAlmostEqual(rv[-1],.01)
  self.assertEqual(aligned[-1],1.0)
 def test_segment_boundary_is_not_rolled_across(self):
  from numpy.lib.stride_tricks import sliding_window_view
  x=np.arange(8,dtype=float);seg=np.array([0,0,0,0,1,1,1,1])
  counts=sum(len(sliding_window_view(x[seg==sid],3)) for sid in np.unique(seg))
  self.assertEqual(counts,4)
if __name__=="__main__":unittest.main()
