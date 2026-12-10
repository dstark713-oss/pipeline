from __future__ import annotations
import argparse,json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from pathlib import Path
from .core import DB_DEFAULT,OUT_DEFAULT,REPORT_DEFAULT,load
from . import modules
def run(db=DB_DEFAULT,out=OUT_DEFAULT,report=REPORT_DEFAULT):
 meta,data=load(db);out=Path(out);out.mkdir(parents=True,exist_ok=True)
 funcs={"distribution":lambda:modules.distribution(data,out),"temporal":lambda:modules.temporal(data,out),"dependence":lambda:modules.dependence(data,out),"cross_asset":lambda:modules.cross_asset(data,out),"lead_lag":lambda:modules.lead_lag(data,out),"regimes":lambda:modules.regimes(data,out)}
 # Modules share immutable arrays and write disjoint artifacts; NumPy vectorized kernels and threaded orchestration.
 with ThreadPoolExecutor(max_workers=len(funcs),thread_name_prefix="eda") as ex:
  fs={k:ex.submit(f) for k,f in funcs.items()};res={k:v.result() for k,v in fs.items()}
 dist=res["distribution"];temp,roll=res["temporal"];dep=res["dependence"];cross=res["cross_asset"];lag=res["lead_lag"];reg=res["regimes"]
 heavy=sum(r["excess_kurtosis"]>3 for r in dist if r["excess_kurtosis"] is not None);skew=sum(abs(r["skew"])>.75 for r in dist if r["skew"] is not None)
 persistent={r["instrument"] for r in dep if r["transform"]=="absolute" and r["lag"] in (1,5,20) and r["acf"] is not None and r["acf"]>.15}
 unstable=sum(r["metric"]=="volatility" and r["mean"]>0 and r["std"]/r["mean"]>.5 for r in roll)
 lines=["# Global Macro EDA — Data Atlas","",f"Generated UTC: {datetime.now(timezone.utc).isoformat()}","",
 f"- Processing version: {meta.get('processing_version')}","- Instruments: "+str(len(data)),"- Six descriptive modules run concurrently; inner numeric operations are vectorized.",
 "- This is characterization/model-design context, not a hypothesis sweep, validated edge, causal analysis or strategy.",
 "- Fundamental/information-structure features excluded. Close availability is upstream panel responsibility; not re-audited here.","","## Universe","",
 "| Instrument | Group | Series | N returns/changes | First | Last |","|---|---|---|---:|---|---|"]
 for iid,s in sorted(data.items()):
  if s["group"]=="volume_proxy":continue
  lines.append(f"| {iid} | {s['group']} | {s['series_type']} | {len(s['returns'])} | {str(s['return_dates'][0]) if len(s['returns']) else ''} | {str(s['return_dates'][-1]) if len(s['returns']) else ''} |")
 lines += ["","## Descriptive implications for model design","",
 f"- {heavy} series with excess kurtosis above 3: examine robust/quantile objectives and tail-aware evaluation; don't assume Gaussian errors.",
 f"- {skew} series with |skew| above 0.75: consider asymmetric loss/conditional tail treatment.",
 f"- {len(persistent)} series flagged for absolute-return dependence (ACF >0.15 at lag 1/5/20): volatility-state or conditional-risk models may be relevant; this is not directional alpha.",
 f"- {unstable} rolling-volatility summaries have coefficient of variation >0.5: investigate state-dependent normalization/adaptation, with walk-forward validation.",
 "- Pearson/Spearman divergence in matched cross-asset relationships motivates checking nonlinear transforms/conditional models, not causal interpretation.",
 "- Descriptive lead-lag patterns can motivate a small Stage-5 hypothesis set only after availability, dependence, multiple testing and time-split controls.",
 "- State-conditioned differences are retrospective full-sample summaries; state thresholds must be recalibrated inside training folds.",
 "","## Module outputs","",
 "| Module | CSV | Contents |","|---|---|---|",
 "| Distribution | distribution.csv | Quantiles, skew, kurtosis, tail frequency |",
 "| Temporal | temporal.csv; rolling_states.csv | Half-sample comparison and segment-aware rolling mean/volatility |",
 "| Dependence | dependence.csv | Return, absolute-return and squared-return ACF |",
 "| Cross asset | cross_asset.csv | Exact start/end interval matched Pearson/Spearman and conditional association |",
 "| Lead/lag | lead_lag.csv | Directional lag maps, segment-safe over common dates |",
 "| Regimes | volatility_states.csv | Return distributions by rolling-volatility state |",
 "","## Boundaries and caveats","",
 "- No p-values, multiple-testing correction, holdout, causality claims, fitted models, trading signals, backtests or P&L.",
 "- Return series are constructed only within processed continuity segments; rolling windows and autocorrelation do not bridge masked/broken chains.",
 "- Cross-asset matches require identical return start/end intervals and never forward-fill stale closes. This does not certify intraday close ordering; that is the upstream decision-panel timing convention.",
 "- Lead/lag lags are successive common observed dates, not universal exchange sessions or calendar-day durations.",
 "- Regime cutoffs use full-sample quantiles for descriptive visualization only; not deployable PIT thresholds.",
 "- Commodity continuous series retain VENDOR_CONTINUOUS_ASSUMPTION, not verified same-contract returns.",
 "- Overlapping rolling windows are dependent; window counts are not independent samples.",
 "- CNYRUBF/IMOEXF volume proxies excluded from price-return blocks.","","## Artifacts",""]
 for f in ("distribution.csv","temporal.csv","rolling_states.csv","dependence.csv","cross_asset.csv","lead_lag.csv","volatility_states.csv"):lines.append(f"- data/gm_dataset/eda/{f}")
 report=Path(report);report.parent.mkdir(parents=True,exist_ok=True);report.write_text("\n".join(lines)+"\n",encoding="utf-8")
 return {"processing_version":meta.get("processing_version"),"instrument_count":len(data),"module_rows":{k:(len(v[0]) if k=="temporal" else len(v)) for k,v in res.items()},"report":str(report),"output_dir":str(out),"parallel_modules":len(funcs)}
def main():
 p=argparse.ArgumentParser(description="Run modular descriptive Global Macro EDA Data Atlas");p.add_argument("--processed-db",default=str(DB_DEFAULT));p.add_argument("--output-dir",default=str(OUT_DEFAULT));p.add_argument("--report",default=str(REPORT_DEFAULT));a=p.parse_args()
 r=run(a.processed_db,a.output_dir,a.report);print("EDA DATA ATLAS COMPLETE");print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
