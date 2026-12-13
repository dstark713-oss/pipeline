from __future__ import annotations
import unittest
import numpy as np
import pandas as pd
from scripts.global_macro_research.c1_stage_b_ridge import (
    prepare_panel, metrics, holm, paired_block_ci, walk_forward
)

class StageBRidgeTests(unittest.TestCase):
    def synthetic_c1(self,n=12):
        dates=pd.date_range("2020-01-02",periods=n,freq="B")
        rows=[]
        for d in dates:
            own=[.001,-.002,.003]
            for target,predictor,ext in [
                ("IMOEX","SP500_INDEX",.01),("IMOEX","VIX",-.02),("RGBI","CNYRUB_TOM",.03)
            ]:
                r={"decision_date":d,"target_instrument":target,"predictor_instrument":predictor,
                   "predictor_return":ext,"target_source_close_date":d-pd.Timedelta(days=1),
                   "own_return_1":own[0],"own_return_5":own[1],"own_return_20":own[2]}
                for h in (1,5,20):
                    r[f"future_return_h{h}"]=.0001*h+ext*.001
                    r[f"target_end_close_date_h{h}"]=d+pd.Timedelta(days=h)
                    r[f"target_status_h{h}"]="OK"
                rows.append(r)
        return pd.DataFrame(rows)

    def test_prepare_panel_collapses_pairs_and_keeps_external_features(self):
        p=prepare_panel(self.synthetic_c1())
        self.assertEqual(len(p),24)
        self.assertEqual(p.groupby("target_instrument").size().to_dict(),{"IMOEX":12,"RGBI":12})
        self.assertIn("external_sp500",p.columns)
        self.assertIn("external_vix",p.columns)
        self.assertIn("external_cnyrub",p.columns)
        self.assertFalse(p.duplicated(["target_instrument","decision_date"]).any())

    def test_metrics_and_holm(self):
        m=metrics(np.array([1.,2.,3.]),np.array([1.,2.,2.]))
        self.assertAlmostEqual(m["rmse"],np.sqrt(1/3))
        self.assertEqual(holm([.01,.04,.03]),[.03,.06,.06])

    def test_block_bootstrap_is_deterministic_and_reports_insufficient_n(self):
        x=np.linspace(-1,1,120)
        a=paired_block_ci(x,reps=200,block=20,seed=7)
        b=paired_block_ci(x,reps=200,block=20,seed=7)
        self.assertEqual(a,b)
        self.assertEqual(a["n"],120)
        self.assertTrue(np.isfinite(a["ci_low"]))
        short=paired_block_ci(np.arange(50.),reps=100,block=40)
        self.assertTrue(np.isnan(short["p"]))

    def test_monthly_walk_forward_produces_purged_oos_predictions(self):
        dates=pd.date_range("2017-01-02",periods=520,freq="B")
        rows=[]
        rng=np.random.default_rng(12)
        for target in ("IMOEX","RGBI"):
            for i,d in enumerate(dates):
                ext=rng.normal(0,.01)
                own1=rng.normal(0,.01); own5=rng.normal(0,.02); own20=rng.normal(0,.03)
                row={"target_instrument":target,"decision_date":d,
                     "own_return_1":own1,"own_return_5":own5,"own_return_20":own20,
                     "external_sp500":ext,"external_vix":-ext,
                     "external_cnyrub":ext,"future_return_h1":.2*own1+.1*ext+rng.normal(0,.01),
                     "future_return_h5":.2*own5+.1*ext+rng.normal(0,.02),
                     "future_return_h20":.2*own20+.1*ext+rng.normal(0,.03)}
                for h in (1,5,20): row[f"target_end_close_date_h{h}"]=d+pd.Timedelta(days=h)
                rows.append(row)
        p=pd.DataFrame(rows)
        oos=walk_forward(p,min_train=80)
        self.assertFalse(oos.empty)
        self.assertTrue(oos.decision_date.min()>dates[100])
        self.assertTrue((oos.train_n>=80).all())
        self.assertEqual(set(oos.target_instrument),{"IMOEX","RGBI"})

if __name__=="__main__": unittest.main()
