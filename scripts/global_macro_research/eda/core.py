from __future__ import annotations
import csv, sqlite3
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
DB_DEFAULT=ROOT/"data/gm_dataset/global_macro_processed.sqlite"
OUT_DEFAULT=ROOT/"data/gm_dataset/eda"
REPORT_DEFAULT=ROOT/"docs/research/global_macro_trading/reports/eda/eda_atlas.md"
YIELDS={"US10Y","US5Y","US13W"}; VOLUME={"CNYRUBF","IMOEXF"}
ASSETS={"CNYRUB_TOM","IMOEX","RGBI","SP500_INDEX","NASDAQ100_INDEX","BTCUSDT_SPOT","ETHUSDT_SPOT","BRENT_FUT_YAHOO","GOLD_FUT_YAHOO","COPPER_FUT_YAHOO"}
MARKERS={"VIX","DXY","US10Y","US5Y","US13W"}
GROUP={**{i:"asset" for i in ASSETS},**{i:"marker" for i in MARKERS},**{i:"volume_proxy" for i in VOLUME}}
def load(path):
 if not Path(path).exists(): raise FileNotFoundError(f"Processed SQLite missing: {path}; run process_dataset.py first")
 c=sqlite3.connect(Path(path).resolve().as_uri()+"?mode=ro",uri=True);c.row_factory=sqlite3.Row;c.execute("PRAGMA query_only=ON")
 try:
  meta=dict(c.execute("SELECT key,value FROM metadata")); ins={r["instrument_id"]:dict(r) for r in c.execute("SELECT * FROM instruments")}
  raw=[dict(r) for r in c.execute("SELECT instrument_id,observation_date,close,status,continuity_segment FROM observations ORDER BY instrument_id,observation_date,source_candle_time")]
 finally:c.close()
 if meta.get("processing_version")!="2026-12-09-fast-pass-v4":raise RuntimeError("Unexpected processed DB version: "+str(meta.get("processing_version")))
 grouped={}
 for r in raw:grouped.setdefault(r["instrument_id"],[]).append(r)
 data={}
 for iid,rs in grouped.items():
  u=[r for r in rs if r["status"]=="USABLE" and r["close"] is not None];cl=np.asarray([r["close"] for r in u],float);dt=np.asarray([r["observation_date"] for r in u],dtype="datetime64[D]");sg=np.asarray([r["continuity_segment"] for r in u],int)
  if iid in VOLUME or len(cl)<2: ret=np.array([]);rd=np.array([],dtype="datetime64[D]");rstart=np.array([],dtype="datetime64[D]");rseg=np.array([],int)
  else:
   ok=sg[1:]==sg[:-1]
   if iid in YIELDS: rawret=(cl[1:]-cl[:-1])*10.
   else:
    ok &= (cl[1:]>0)&(cl[:-1]>0);rawret=np.full(len(cl)-1,np.nan);p=(cl[1:]>0)&(cl[:-1]>0);rawret[p]=np.log(cl[1:][p]/cl[:-1][p])
   ret=rawret[ok];rd=dt[1:][ok];rstart=dt[:-1][ok];rseg=sg[1:][ok]
  data[iid]={"id":iid,"group":GROUP.get(iid,"unclassified"),"description":ins.get(iid,{}).get("description",""),"dates":dt,"closes":cl,"segments":sg,"returns":ret,"return_dates":rd,"return_start_dates":rstart,"return_segments":rseg,"series_type":"yield_change_bps" if iid in YIELDS else "log_return"}
 return meta,data
def corr(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);ok=np.isfinite(x)&np.isfinite(y);x=x[ok];y=y[ok]
 if len(x)<3 or np.std(x)==0 or np.std(y)==0:return None
 return float(np.corrcoef(x,y)[0,1])
def ranks(x):
 x=np.asarray(x);o=np.argsort(x,kind="mergesort");s=x[o];r=np.empty(len(x),float);i=0
 while i<len(x):
  j=i+1
  while j<len(x) and s[j]==s[i]:j+=1
  r[o[i:j]]=(i+1+j)/2.;i=j
 return r
def rho(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);ok=np.isfinite(x)&np.isfinite(y)
 return corr(ranks(x[ok]),ranks(y[ok])) if ok.sum()>=3 else None
def write(path,rows):
 Path(path).parent.mkdir(parents=True,exist_ok=True)
 if not rows:Path(path).write_text("",encoding="utf-8");return
 with open(path,"w",newline="",encoding="utf-8-sig") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),extrasaction="ignore");w.writeheader()
  for r in rows:w.writerow({k:(v.item() if isinstance(v,np.generic) else v) for k,v in r.items()})
