from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .data import DEFAULT_DB, DEFAULT_DECISION_DB, ROOT, TARGET_IDS, load_inputs
from .coordinates import build_raw_coordinate_panel
from .eda_states_features import build_eda_state_descriptors
from .eda_states_membership import fit_membership_transform, transform_memberships
from .eda_states_design import build_eda_design_matrix
from .eda_states_profiles import period_label
from .h6_common import monthly_expanding_folds, build_future_targets, source_anchor_timestamps, select_profile_training_observations
from .hmm_inputs import fit_hmm_a, fit_hmm_b, transform_hmm_a_raw, transform_hmm_b
from .hmm_model import fit_diagonal_hmm\nfrom .hmm_alignment import align_centroids, project_prior_hmm_a_centroids, project_prior_hmm_b_centroids, reorder_model_states
from .hmm_sequences import contiguous_runs, filter_with_gaps
from .hmm_inference import build_hmm_confirmatory_tests\nfrom .hmm_profiles import build_hmm_stability
from .hmm_report import build_hmm_report

DEFAULT_OUTPUT = ROOT / "data" / "gm_dataset" / "h6_shared_state" / "hmm"
DEFAULT_REPORT = ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "h6_hmm_report.md"
BRANCHES = ("HMM-A", "HMM-B")
STATE_COUNTS = (2, 3)


def _git_commit():
    try:
        return subprocess.run(["git","rev-parse","HEAD"],cwd=ROOT,check=True,
                              capture_output=True,text=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _fingerprint(frame):
    return hashlib.sha256(pd.util.hash_pandas_object(frame,index=True).to_numpy().tobytes()).hexdigest()


def _write_frame(frame, path):
    path.parent.mkdir(parents=True,exist_ok=True)
    try:
        frame.to_parquet(path,index=False)
        return path
    except (ImportError,ValueError):
        path=path.with_suffix(".csv")
        frame.to_csv(path,index=False)
        return path


def _attach_fold_data(memberships, target_frame, anchors, fold, indices, dates, date_to_index):
    frame=memberships.drop(columns=[f"{iid}__source_anchor" for iid in TARGET_IDS],errors="ignore").copy()
    extras={c:target_frame.iloc[fold.train_indices if len(frame)==len(fold.train_indices) else fold.test_indices][c].to_numpy()
            for c in target_frame.columns if c!="decision_date"}
    idx=fold.train_indices if len(frame)==len(fold.train_indices) else fold.test_indices
    for iid in TARGET_IDS:
        extras[f"{iid}__source_anchor"]=np.asarray(anchors[iid],dtype=object)[idx]
    date_values=dates.astype(str).to_numpy()
    ts=pd.to_datetime(date_values)
    periods=np.select([ts<pd.Timestamp("2020-01-01"),ts<pd.Timestamp("2022-01-01"),ts<pd.Timestamp("2024-01-01")],
                      ["pre_2020","2020_2021","2022_2023"],default="2024_onward")
    metadata=pd.DataFrame({"fold_id":np.full(len(frame),fold.fold_id),
                           "first_oos_date":np.full(len(frame),fold.test_start),
                           "decision_index":[date_to_index[v] for v in date_values],
                           "period":periods})
    return pd.concat([frame.reset_index(drop=True),pd.DataFrame(extras),metadata],axis=1)


def _fit_target_models(train_panel, k, branch, posterior):
    from .eda_states_design import build_incremental_hmm_design
    from .hmm_inference import build_hmm_confirmatory_tests
    records={}
    enriched=train_panel.copy()
    for j in range(k-1):
        enriched[f"hmm__posterior_state_{j}"]=posterior[:,j]
    src=build_eda_design_matrix(enriched,k)
    for col in src.columns:
        if col!="design_available":
            enriched[col]=src[col].to_numpy()
    for iid in TARGET_IDS:
        for horizon in (5,20):
            selected=select_profile_training_observations(enriched,iid,horizon,str(enriched.first_oos_date.iloc[0]))
            target_key=f"{iid}__H{horizon}"
            names=[c for c in enriched.columns if c.startswith("src__")] + [f"hmm__posterior_state_{j}" for j in range(k-1)]
            y=pd.to_numeric(selected[target_key],errors="coerce").to_numpy(dtype=float)
            x=selected[names].to_numpy(dtype=float)
            valid=np.isfinite(y)&np.isfinite(x).all(axis=1)
            y,x=y[valid],x[valid]
            baseline=float(np.mean(y)) if len(y) else np.nan
            matrix=np.column_stack([np.ones(len(y)),x]) if len(y) else np.empty((0,len(names)+1))
            status="FITTED" if len(y)>matrix.shape[1] and np.linalg.matrix_rank(matrix)==matrix.shape[1] else "RANK_OR_SAMPLE_FAILURE"
            beta=np.linalg.lstsq(matrix,y,rcond=None)[0] if status=="FITTED" else None
            records[(branch,str(enriched.fold_id.iloc[0]),k,iid,horizon)]={"baseline":baseline,"beta":beta,"status":status,"n":len(y),"feature_names":names}
    return records


def run_hmm_walk_forward(inputs=None, *, output_dir=DEFAULT_OUTPUT, report_path=DEFAULT_REPORT, progress=True):
    if inputs is None:
        inputs=load_inputs(DEFAULT_DB,DEFAULT_DECISION_DB)
    raw_a=build_raw_coordinate_panel(inputs)
    raw_b=build_eda_state_descriptors(inputs)
    targets=build_future_targets(inputs)
    anchors=source_anchor_timestamps(inputs,inputs.decision_dates)
    dates=raw_b.decision_date.astype(str)
    if dates.tolist()!=targets.decision_date.astype(str).tolist():
        raise ValueError("HMM inputs and targets must share exact canonical decision grid")
    folds=monthly_expanding_folds(dates)
    date_to_index={v:i for i,v in enumerate(dates)}
    output_dir=Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
    oos_parts=[]; fit_rows=[]; transform_rows=[]; alignment_rows=[]; train_models={}\n    previous_models={}
    total=len(folds)*len(BRANCHES)*len(STATE_COUNTS); done=0
    for fold in folds:
        train_idx,oos_idx=fold.train_indices,fold.test_indices
        train_b=raw_b.iloc[train_idx].reset_index(drop=True)
        oos_b=raw_b.iloc[oos_idx].reset_index(drop=True)
        mem_transform=fit_membership_transform(train_b)
        train_mem=transform_memberships(train_b,mem_transform)
        oos_mem=transform_memberships(oos_b,mem_transform)
        train_panel=_attach_fold_data(train_mem,targets,anchors,fold,train_idx,train_mem.decision_date,date_to_index)
        oos_panel=_attach_fold_data(oos_mem,targets,anchors,fold,oos_idx,oos_mem.decision_date,date_to_index)
        train_a_raw=raw_a.iloc[train_idx].reset_index(drop=True)
        oos_a_raw=raw_a.iloc[oos_idx].reset_index(drop=True)
        for branch in BRANCHES:
            if branch=="HMM-A":
                transform,train_x=fit_hmm_a(train_a_raw)
                oos_x=transform_hmm_a_raw(oos_a_raw,transform)
                columns=transform.output_columns
                scaler_meta={"m0_medians":transform.m0_scaler.medians,"m0_iqrs":transform.m0_scaler.iqrs}
                explained=transform.pca.explained_variance_ratio_.tolist()
            else:
                transform,train_x=fit_hmm_b(train_b)
                oos_x=transform_hmm_b(oos_b,transform)
                columns=transform.output_columns
                scaler_meta={"medians":transform.medians.tolist(),"scales":transform.scales.tolist()}
                explained=[]
            for k in STATE_COUNTS:
                done+=1
                train_valid=np.isfinite(train_x).all(axis=1)
                oos_valid=np.isfinite(oos_x).all(axis=1)
                train_positions=train_panel.decision_index.to_numpy(dtype=int)[train_valid]
                oos_positions=oos_panel.decision_index.to_numpy(dtype=int)[oos_valid]
                tx=train_x[train_valid]
                ox=oos_x[oos_valid]
                lengths=[len(run) for run in contiguous_runs(train_positions)]
                model=fit_diagonal_hmm(tx,lengths,k) if len(tx) else None
                if model is None:
                    train_post=np.full((len(tx),k),np.nan)
                    oos_post=np.full((len(ox),k),np.nan)
                    resets=np.ones(len(ox),dtype=bool)
                    reset_reasons=np.full(len(ox),"INVALID_FIT",dtype=object)
                    fit_status="INVALID_NO_CONVERGED_START"
                else:
                    train_post=model.filter_sequences(tx,lengths)
                    final_post=train_post[-1] if len(train_post) else None
                    final_pos=int(train_positions[-1]) if len(train_positions) else None
                    oos_post,resets,reset_reasons,_,_=filter_with_gaps(
                        model,ox,oos_positions,initial_posterior=final_post,
                        previous_position=final_pos,initial_distribution=model.startprob_)
                    fit_status="FITTED"
                    fit_rows.append({"fold_id":fold.fold_id,"branch":branch,"k":k,
                                     "status":fit_status,"converged":model.converged_,
                                     "iterations":model.n_iter_,"train_log_likelihood":model.log_likelihood_,
                                     "n_train":len(tx),"n_train_sequences":len(lengths),
                                     "startprob":model.startprob_.tolist(),
                                     "transition_matrix":model.transmat_.tolist(),
                                     "means":model.means_.tolist(),"covariances":model.covars_.tolist()})
                # Keep the canonical OOS grid; unavailable input rows retain NaN posterior.
                panel=oos_panel.copy()\n                eda_design=build_eda_design_matrix(panel,k)\n                for design_column in eda_design.columns:\n                    if design_column != "design_available":\n                        panel[design_column]=eda_design[design_column].to_numpy()
                posterior_full=np.full((len(panel),k),np.nan)
                reset_full=np.ones(len(panel),dtype=bool)
                reason_full=np.full(len(panel),"INPUT_UNAVAILABLE",dtype=object)
                posterior_full[np.flatnonzero(oos_valid)]=oos_post
                reset_full[np.flatnonzero(oos_valid)]=resets
                reason_full[np.flatnonzero(oos_valid)]=reset_reasons
                for state in range(k):
                    panel[f"hmm__posterior_state_{state}"]=posterior_full[:,state]
                panel["hmm_fit_status"]=fit_status
                panel["hmm_reset"]=reset_full
                panel["hmm_reset_reason"]=reason_full
                panel["hmm_branch"]=branch
                panel["k"]=k
                oos_parts.append(panel)
                if model is not None:
                    train_enriched=train_panel.copy()
                    train_post_full=np.full((len(train_panel),k),np.nan)
                    train_post_full[np.flatnonzero(train_valid)]=train_post
                    for state in range(k):
                        train_enriched[f"hmm__posterior_state_{state}"]=train_post_full[:,state]
                    train_models.update(_fit_target_models(train_enriched,k,branch,train_post_full))\n                    for state in range(k):\n                        w=train_post[:,state] if len(train_post) else np.array([])\n                        fit_rows[-1].setdefault("train_state_mass",[]).append(float(np.mean(w)) if len(w) else np.nan)\n                        fit_rows[-1].setdefault("train_state_ess",[]).append(float(np.sum(w)**2/np.sum(w*w)) if len(w) and np.sum(w*w)>0 else 0.0)
                transform_rows.append({"fold_id":fold.fold_id,"branch":branch,"k":k,
                                       "input_columns":columns,"transform_metadata":scaler_meta,
                                       "pca_explained_variance_ratio":explained,
                                       "fit_status":fit_status})
            del transform,train_x,oos_x
        if progress:
            print(f"HMM folds {fold.fold_id}: completed")
        del train_b,oos_b,train_panel,oos_panel,train_mem,oos_mem
    oos=pd.concat(oos_parts,ignore_index=True)
    inference_parts=[]
    for branch in BRANCHES:
        branch_frame=oos[oos.hmm_branch==branch]
        for k in STATE_COUNTS:
            frame=branch_frame[branch_frame.k==k].copy()
            baselines={(fold_id,iid,h):v["baseline"] for (fold_id,kk,iid,h),v in train_models.items()
                       if kk==k for fold_id in [fold_id]}
            tests=build_hmm_confirmatory_tests(frame,baselines,branch)
            inference_parts.append(tests)
    inference=pd.concat(inference_parts,ignore_index=True)
    output_dir.mkdir(parents=True,exist_ok=True)
    paths={}
    paths["oos"]=_write_frame(oos,output_dir/"oos_filtered_posteriors.parquet")
    paths["fits"]=_write_frame(pd.DataFrame(fit_rows),output_dir/"fold_hmm_fits.parquet")
    paths["transforms"]=_write_frame(pd.DataFrame(transform_rows),output_dir/"fold_transforms.parquet")\n    paths["alignment"]=_write_frame(pd.DataFrame(alignment_rows),output_dir/"state_alignment.parquet")
    paths["inference"]=_write_frame(inference,output_dir/"target_cell_inference.csv")\n    paths["support"]=_write_frame(support_frame,output_dir/"source_state_support.csv")\n    paths["stability"]=_write_frame(stability_frame,output_dir/"target_cell_stability.csv")
    metadata={"schema_version":"h6_hmm_run_v1","created_utc":datetime.now(timezone.utc).isoformat(),
              "code_commit":_git_commit(),"decision_rows":len(raw_b),"fold_count":len(folds),
              "branches":list(BRANCHES),"hypotheses":len(inference),
              "seeds":[29,30,31,32,33],"max_iter":200,"tolerance":1e-4,
              "covariance_floor":1e-6,"input_fingerprints":{"m0_coordinates":_fingerprint(raw_a),
              "eda_descriptors":_fingerprint(raw_b),"targets":_fingerprint(targets)},
              "status":"HMM_RAW_P_VALUES_ONLY_FINAL_140_FAMILY_INCOMPLETE"}
    (output_dir/"run_metadata.json").write_text(json.dumps(metadata,indent=2,default=str),encoding="utf-8")
    report_path=Path(report_path); report_path.parent.mkdir(parents=True,exist_ok=True)
    report_path.write_text(build_hmm_report(output_dir),encoding="utf-8")
    return {"oos":paths["oos"],"fits":paths["fits"],"transforms":paths["transforms"],
            "inference":paths["inference"],"support":paths["support"],"stability":paths["stability"],"report":report_path,"inference_frame":inference,"stability_frame":stability_frame}


def run_hmm_from_paths(processed_db=DEFAULT_DB,decision_db=DEFAULT_DECISION_DB,**kwargs):
    return run_hmm_walk_forward(load_inputs(processed_db,decision_db),**kwargs)
