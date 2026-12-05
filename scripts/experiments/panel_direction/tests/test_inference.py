import tempfile
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from scripts.experiments.panel_direction.config import HORIZONS, MODEL_CANDIDATES, MODEL_FEATURE_SPECS
from scripts.experiments.panel_direction.inference import (
    HAC_SENSITIVITY_LAGS, PRIMARY_HAC_LAG, _holm_adjust, _hac_mean_test, _moving_block_bss_ci,
    _validate_predictions, run_stage5, write_stage5_report
)

def synthetic_predictions(n_per_fold=30):
    dates=pd.bdate_range("2020-01-01",periods=5*n_per_fold+70)
    rows=[]
    for h in HORIZONS:
        for fold in range(1,6):
            # Mimic real Stage 3: longer forward horizons have fewer valid OOS labels.
            n_this_horizon=n_per_fold-HORIZONS.index(h)
            for j in range(n_this_horizon):
                i=(fold-1)*n_this_horizon+j
                y=int((i%7) not in (0,1,2))
                date=dates[i]
                target=dates[i+h]
                prevalence=0.55
                p_model=0.80 if y else 0.20
                p_sign=0.60 if (i%2) else 0.40
                for model in MODEL_CANDIDATES:
                    for spec in MODEL_FEATURE_SPECS:
                        rows.append({"date":date,"target_date":target,"horizon":h,"fold":fold,
                          "label_up":y,"model_name":model,"feature_spec":spec,
                          "p_up_model":p_model,"p_up_prevalence":prevalence,
                          "p_up_sign_last_block":p_sign,"sign_baseline_available":True})
    return pd.DataFrame(rows)

class Stage5InferenceTests(unittest.TestCase):
    def test_hac_sensitivity_lags_match_frozen_design(self):
        self.assertEqual(PRIMARY_HAC_LAG,59)
        self.assertEqual(HAC_SENSITIVITY_LAGS,(119,239))
        self.assertNotIn(PRIMARY_HAC_LAG,HAC_SENSITIVITY_LAGS)
    def test_holm_step_down(self):
        np.testing.assert_allclose(_holm_adjust([.01,.04,.03]),[.03,.06,.06])
    def test_hac_detects_positive_mean(self):
        result=_hac_mean_test(np.tile([.1,.2,.15],100),59)
        self.assertGreater(result["mean_improvement"],0)
        self.assertLess(result["p_one_sided"],.05)
        self.assertGreater(result["hac_ci95_low"],0)
    def test_moving_block_bootstrap_is_deterministic(self):
        losses=[(np.array([.1,.2,.1,.3]*20),np.array([.3,.4,.3,.5]*20))]
        a=_moving_block_bss_ci(losses,10,200,123)
        b=_moving_block_bss_ci(losses,10,200,123)
        self.assertEqual(a,b)
        self.assertGreater(a["bss_ci95_low"],0)
    def test_prediction_validation_requires_exact_family_and_keys(self):
        n_per_fold=30
        frame=synthetic_predictions(n_per_fold=n_per_fold)
        checked=_validate_predictions(frame)
        self.assertEqual(checked[["model_name","feature_spec","horizon"]].drop_duplicates().shape[0],36)
        # Different horizons are allowed to have different OOS sample sizes.
        for h in HORIZONS:
            per_candidate=checked.loc[checked.horizon.eq(h)].groupby(
                ["model_name","feature_spec"]
            ).size()
            self.assertEqual(per_candidate.nunique(),1)
        self.assertEqual(
            checked.loc[checked.horizon.eq(HORIZONS[0])].groupby(
                ["model_name","feature_spec"]
            ).size().iloc[0], 5*n_per_fold
        )
        self.assertEqual(
            checked.loc[checked.horizon.eq(HORIZONS[1])].groupby(
                ["model_name","feature_spec"]
            ).size().iloc[0], 5*(n_per_fold-1)
        )
        bad=frame.copy()
        bad.loc[0,"date"]=bad.loc[0,"date"]+pd.Timedelta(days=1000)
        bad.loc[0,"target_date"]=bad.loc[0,"target_date"]+pd.Timedelta(days=1000)
        with self.assertRaisesRegex(ValueError,"different OOS keys"):
            _validate_predictions(bad)
    def test_prediction_validation_rejects_duplicate_rows(self):
        frame=synthetic_predictions()
        bad=pd.concat([frame,frame.iloc[[0]]],ignore_index=True)
        with self.assertRaisesRegex(ValueError,"Duplicate Stage 4 prediction keys"):
            _validate_predictions(bad)
    def test_prediction_validation_rejects_noninteger_labels(self):
        frame=synthetic_predictions()
        frame["label_up"]=frame["label_up"].astype(float)
        frame.loc[0,"label_up"]=0.5
        with self.assertRaisesRegex(ValueError,"label_up must contain finite integer values"):
            _validate_predictions(frame)
    def test_full_stage5_runs_36_comparisons_and_outputs(self):
        frame=synthetic_predictions()
        with tempfile.TemporaryDirectory() as tmp:
            result=run_stage5(frame,Path(tmp),bootstrap_replicates=100)
            self.assertEqual(len(result["comparisons"]),36)
            self.assertEqual(len(result["fold_results"]),180)
            self.assertEqual(len(result["bootstrap_results"]),108)
            self.assertTrue(result["comparisons"]["brier_skill_vs_prevalence"].gt(0).all())
            self.assertTrue(result["comparisons"]["statistical_gate_pass"].all())
            self.assertTrue(result["comparison_path"].exists())
            self.assertTrue(result["metadata_path"].exists())
            report=write_stage5_report(result,Path(tmp)/"PANEL_DIRECTION_STAGE5_INFERENCE_REPORT.md")
            self.assertTrue(report.exists())
            self.assertIn("Stage 5 Statistical Inference Report",report.read_text(encoding="utf-8"))

if __name__=="__main__":
    unittest.main()
