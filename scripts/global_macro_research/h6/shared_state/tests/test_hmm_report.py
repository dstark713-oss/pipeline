from __future__ import annotations

import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import pandas as pd

from scripts.global_macro_research.h6.shared_state.data import TARGET_IDS
from scripts.global_macro_research.h6.shared_state.hmm_report import _read, build_hmm_report
from scripts.global_macro_research.h6.shared_state.hmm_walk_forward import _write_frame


class HMMReportTests(unittest.TestCase):
    def test_read_recovers_legacy_parquet_bytes_with_csv_suffix(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "target_cell_inference.csv").write_bytes(b"PAR1legacy-parquet-payload")
            expected = pd.DataFrame({"value": [1]})
            with patch("scripts.global_macro_research.h6.shared_state.hmm_report.pd.read_parquet",
                       return_value=expected) as read_parquet:
                actual = _read(root, "target_cell_inference")
            read_parquet.assert_called_once_with(root / "target_cell_inference.csv")
            pd.testing.assert_frame_equal(actual, expected)

    def test_write_frame_respects_csv_suffix(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            frame = pd.DataFrame({"value": [1, 2], "label": ["alpha", "beta"]})
            path = _write_frame(frame, root / "target_cell_inference.csv")

            self.assertEqual(path.suffix, ".csv")
            self.assertTrue(path.read_text(encoding="utf-8").startswith("value,label"))
            pd.testing.assert_frame_equal(pd.read_csv(path), frame)

    def test_report_contains_all_80_tests_and_gate_cells(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            inference=[]
            stability=[]
            support=[]
            for branch in ("HMM-A","HMM-B"):
                for k in (2,3):
                    for iid in TARGET_IDS:
                        for horizon in (5,20):
                            inference.append({"test_id":f"{branch}|{iid}|H{horizon}|K{k}",
                                "model":branch,"instrument_id":iid,"horizon":horizon,"k":k,
                                "status":"TESTED","n_observations":300,"hac_lag":horizon-1,
                                "test_statistic":2.0,"degrees_of_freedom":k-1,"p_value":0.1,
                                "tested_coordinates":["hmm__posterior_state_0"]})
                            stability.append({"branch":branch,"k":k,"target_instrument_id":iid,
                                "target_horizon":horizon,"state_support_pass":True,"supported_states":k,
                                "state_count":k,"positive_direction_periods":2,"negative_direction_periods":1,
                                "direction_consistency_pass":True,"max_positive_contribution_share":0.4,
                                "positive_contribution_concentration_pass":True,"2024_model_mse":1.0,
                                "2024_baseline_mse":1.0,"2024_relative_mse_degradation":0.0,
                                "2024_degradation_pass":True,"target_cell_stability_pass":True})
                            for state in range(k):
                                for period in ("pre_2020","2020_2021","2022_2023","2024_onward"):
                                    support.append({"branch":branch,"k":k,"target_instrument_id":iid,
                                        "target_horizon":horizon,"state":state,"period":period,
                                        "kish_ess":80.0,"period_support_pass":True})
            pd.DataFrame(inference).to_csv(root/"target_cell_inference.csv",index=False)
            pd.DataFrame(stability).to_csv(root/"target_cell_stability.csv",index=False)
            pd.DataFrame(support).to_csv(root/"source_state_support.csv",index=False)
            pd.DataFrame([{"converged":True,"status":"FITTED","train_state_support_pass":True}]).to_csv(root/"fold_hmm_fits.csv",index=False)
            pd.DataFrame().to_csv(root/"fold_transforms.csv",index=False)
            pd.DataFrame([{"fold_id":"2020-01","branch":"HMM-A","k":2,"alignment_status":"INITIAL_CANONICAL_FIT"}]).to_csv(root/"state_alignment.csv",index=False)
            (root/"run_metadata.json").write_text(json.dumps({"created_utc":"test","code_commit":"abc",
                "decision_rows":1000,"fold_count":12,"seeds":[29,30,31,32,33],
                "max_iter":200,"tolerance":1e-4,"covariance_floor":1e-6,
                "minimum_train_state_mass":0.05,"minimum_train_state_ess":60}),encoding="utf-8")
            report=build_hmm_report(root)
            self.assertIn("HMM hypotheses emitted: 80 / 80",report)
            self.assertIn("Stability gates: all 80 target cells",report)
            self.assertIn("Final Holm(140): BLOCKED",report)


if __name__=="__main__":
    unittest.main()
