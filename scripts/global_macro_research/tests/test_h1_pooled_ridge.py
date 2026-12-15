from __future__ import annotations

import unittest
import numpy as np
import pandas as pd

from scripts.global_macro_research.h1_pooled_ridge import training_dates_for_month, cutoff_tie, top5_metrics
from scripts.global_macro_research.h1_pooled_logreg import ASSET_IDS, build_model_panel


class H1PooledRidgeTests(unittest.TestCase):
    def make_panel(self, dates):
        rows=[]
        for date in pd.to_datetime(dates):
            for iid in ASSET_IDS:
                rows.append({
                    "decision_date":date,"instrument_id":iid,
                    "max_target_end_close_date_h20":date+pd.Timedelta(days=20),
                })
        return pd.DataFrame(rows)

    def test_h20_maturity_purge_and_tied_dates_retained(self):
        dates=pd.date_range("2020-01-01",periods=5,freq="MS")
        panel=self.make_panel(dates)
        train=training_dates_for_month(panel,pd.Timestamp("2020-05-01"))
        self.assertEqual(set(train.decision_date.unique()),set(pd.to_datetime(dates[:4])))

    def test_cutoff_tie_excludes_top5_metrics(self):
        scores=np.array([.95,.85,.75,.65,.55,.55,.35,.25,.15,.05])
        self.assertTrue(cutoff_tie(scores))
        tie,all_spread,bottom_spread=top5_metrics(scores,np.arange(10,dtype=float))
        self.assertTrue(tie)
        self.assertTrue(np.isnan(all_spread))
        self.assertTrue(np.isnan(bottom_spread))

    def test_unique_cutoff_metrics_defined(self):
        scores=np.arange(10,dtype=float)
        tie,all_spread,bottom_spread=top5_metrics(scores,np.arange(10,dtype=float))
        self.assertFalse(tie)
        self.assertTrue(np.isfinite(all_spread))
        self.assertTrue(np.isfinite(bottom_spread))


if __name__=="__main__":
    unittest.main()
