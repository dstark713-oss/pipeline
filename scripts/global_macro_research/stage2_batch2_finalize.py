from __future__ import annotations

import argparse
from pathlib import Path
import numpy as np
import pandas as pd

from scripts.global_macro_research.stage2_batch2_common import ROOT


def holm(p_values, family_size=3):
    p=np.asarray(p_values,float)
    out=np.full(len(p),np.nan)
    valid=np.flatnonzero(np.isfinite(p))
    order=valid[np.argsort(p[valid])]
    running=0.0
    for rank,idx in enumerate(order):
        running=max(running,(family_size-rank)*p[idx])
        out[idx]=min(1.0,running)
    return out


def main():
    p=argparse.ArgumentParser(description="Apply the frozen joint Batch 2 H5 Holm family")
    p.add_argument("--root",type=Path,default=ROOT/"data/gm_dataset")
    p.add_argument("--report",type=Path,default=ROOT/"docs/research/global_macro_trading/reports/stage2_batch2_primary_inference.md")
    a=p.parse_args()
    specs=[
        ("P2.1","IMOEX",a.root/"stage2_p2_1/IMOEX/paired_inference.csv",a.root/"stage2_p2_1/IMOEX/five_year_stability.csv"),
        ("P2.1","CNYRUB_TOM",a.root/"stage2_p2_1/CNYRUB_TOM/paired_inference.csv",a.root/"stage2_p2_1/CNYRUB_TOM/five_year_stability.csv"),
        ("P2.2","IMOEX",a.root/"stage2_p2_2/paired_inference.csv",a.root/"stage2_p2_2/five_year_stability.csv"),
    ]
    rows=[]
    for hypothesis,target,path,stability_path in specs:
        if not path.exists():
            raise FileNotFoundError(f"Missing primary inference file: {path}")
        df=pd.read_csv(path)
        row=df.loc[df.horizon.eq(5)]
        if row.empty:
            raise ValueError(f"No H5 result in {path}")
        v=row.iloc[0].to_dict()
        v.update({"hypothesis":hypothesis,"target":target,"five_year_file":str(stability_path)})
        if stability_path.exists():
            stab=pd.read_csv(stability_path)
            stab=stab.loc[stab.horizon.eq(5)]
            v["five_year_positive_periods"]=int((stab.relative_mse_reduction>0).sum())
            v["five_year_periods_n"]=int(len(stab))
        else:
            v["five_year_positive_periods"]=np.nan
            v["five_year_periods_n"]=0
        rows.append(v)
    raw=[float(x.get("p_one_sided",np.nan)) for x in rows]
    adjusted=holm(raw,3)
    for i,row in enumerate(rows):
        row["holm_p_family3"]=adjusted[i]
        statistical=(np.isfinite(adjusted[i]) and adjusted[i]<0.05
                     and np.isfinite(row.get("relative_mse_reduction",np.nan))
                     and row["relative_mse_reduction"]>=0.01)
        row["statistical_and_mde_pass"]=bool(statistical)
        row["verdict_status"]="REVIEW_TEMPORAL_STABILITY" if statistical else "KILLED"
    out=pd.DataFrame(rows)
    out_dir=a.root/"stage2_batch2"
    out_dir.mkdir(parents=True,exist_ok=True)
    out.to_csv(out_dir/"joint_h5_holm.csv",index=False)
    lines=["# Stage 2 / Batch 2 — joint H5 primary inference","",
           "Three-test confirmatory family; Holm FWER 5%. A statistically and practically passing result remains pending temporal-stability review before SURVIVED is assigned.",""]
    for row in rows:
        lines += [f"## {row['hypothesis']} → {row['target']}",
                  f"- Relative OOS MSE reduction: {row.get('relative_mse_reduction',np.nan):.3%}",
                  f"- Raw one-sided p: {row.get('p_one_sided',np.nan):.6g}",
                  f"- Holm-adjusted p: {row['holm_p_family3']:.6g}",
                  f"- Five-year positive periods: {row['five_year_positive_periods']} / {row['five_year_periods_n']}",
                  f"- Preliminary status: {row['verdict_status']}",""]
    lines += ["## Decision rule",
              "- KILLED if Holm-adjusted p >= 0.05, relative OOS MSE reduction < 1%, or a primary result is unavailable.",
              "- If both statistical and MDE criteria pass, temporal stability must be reviewed using annual and five-year diagnostics before assigning SURVIVED.",
              "- H20 is secondary and cannot rescue H5.",""]
    a.report.parent.mkdir(parents=True,exist_ok=True)
    a.report.write_text("\n".join(lines),encoding="utf-8")
    print(f"Wrote {a.report} and {out_dir/'joint_h5_holm.csv'}")


if __name__=="__main__":
    main()
