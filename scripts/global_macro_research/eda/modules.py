from __future__ import annotations
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from .core import corr,rho,write
LAGS=(1,2,3,5,10,20,40,60);ROLL=(63,126,252);PAIRLAGS=(1,2,3,5,10,20)
def distribution(data,out):
 rows=[]
 for iid,s in data.items():
  x=s["returns"];n=len(x)
  if s["group"]=="volume_proxy" or n<3:continue
  sd=np.std(x,ddof=1);z=x-x.mean();q=np.quantile(x,[.001,.01,.05,.25,.5,.75,.95,.99,.999])
  rows.append(dict(instrument=iid,group=s["group"],type=s["series_type"],n=n,mean=x.mean(),median=np.median(x),std=sd,skew=np.mean(z**3)/(np.std(x)**3) if sd else None,excess_kurtosis=np.mean(z**4)/(np.std(x)**4)-3 if sd else None,min=x.min(),max=x.max(),positive=np.mean(x>0),negative=np.mean(x<0),q001=q[0],q01=q[1],q05=q[2],q25=q[3],q50=q[4],q75=q[5],q95=q[6],q99=q[7],q999=q[8],abs_gt_3sd=np.mean(np.abs(x)>3*sd) if sd else 0))
 write(out/"distribution.csv",rows);return rows
def temporal(data,out):
 rows=[];roll=[]
 for iid,s in data.items():
  x=s["returns"];seg=s["return_segments"]
  if s["group"]=="volume_proxy" or len(x)<3:continue
  n=len(x);rows.append(dict(instrument=iid,n=n,first=str(s["return_dates"][0]),last=str(s["return_dates"][-1]),mean=x.mean(),std=x.std(ddof=1),mean_first_half=x[:n//2].mean(),mean_second_half=x[n//2:].mean(),std_first_half=x[:n//2].std(ddof=1),std_second_half=x[n//2:].std(ddof=1)))
  for w in ROLL:
   # Calculate windows independently inside continuity segments; never bridge breaks.
   for sid in np.unique(seg):
    z=x[seg==sid]
    if len(z)<w:continue
    a=sliding_window_view(z,w);means=a.mean(axis=1);vol=a.std(axis=1,ddof=1)
    for name,v in (("mean",means),("volatility",vol)):
     q=np.quantile(v,[.1,.5,.9]);roll.append(dict(instrument=iid,segment=int(sid),window=w,metric=name,n_windows=len(v),mean=v.mean(),std=v.std(),q10=q[0],median=q[1],q90=q[2],min=v.min(),max=v.max()))
 write(out/"temporal.csv",rows);write(out/"rolling_states.csv",roll);return rows,roll
def dependence(data,out):
 rows=[]
 for iid,s in data.items():
  x=s["returns"];seg=s["return_segments"]
  if s["group"]=="volume_proxy":continue
  for tr,z in (("return",x),("absolute",np.abs(x)),("squared",x*x)):
   for lag in LAGS:
    pairs=[]
    for sid in np.unique(seg):
     v=z[seg==sid]
     if len(v)>lag:pairs.append((v[:-lag],v[lag:]))
    if not pairs:continue
    a=np.concatenate([p[0] for p in pairs]);b=np.concatenate([p[1] for p in pairs])
    rows.append(dict(instrument=iid,transform=tr,lag=lag,n_pairs=len(a),acf=corr(a,b)))
 write(out/"dependence.csv",rows);return rows
def cross_asset(data,out):
 ids=[i for i,s in data.items() if s["group"]!="volume_proxy" and len(s["returns"])>=100]
 maps={i:{(str(st),str(en)):v for st,en,v in zip(data[i]["return_start_dates"],data[i]["return_dates"],data[i]["returns"])} for i in ids};rows=[]
 for ix,a in enumerate(ids):
  for b in ids[ix+1:]:
   days=sorted(set(maps[a])&set(maps[b]))
   if len(days)<100:continue
   x=np.array([maps[a][d] for d in days]);y=np.array([maps[b][d] for d in days])
   masks=(("all",np.ones(len(x),bool)),("a_up",x>0),("a_down",x<0),("a_abs_high",np.abs(x)>=np.quantile(np.abs(x),.75)),("a_abs_low",np.abs(x)<=np.quantile(np.abs(x),.25)))
   for label,m in masks:
    if m.sum()<30:continue
    rows.append(dict(a=a,b=b,condition=label,n=int(m.sum()),pearson=corr(x[m],y[m]),spearman=rho(x[m],y[m]),mean_b=np.mean(y[m]),mean_abs_b=np.mean(np.abs(y[m]))))
 write(out/"cross_asset.csv",rows);return rows
def lead_lag(data,out):
 ids=[i for i,s in data.items() if s["group"]!="volume_proxy" and len(s["returns"])>=150]
 maps={i:{(str(st),str(en)):(v,int(seg)) for st,en,v,seg in zip(data[i]["return_start_dates"],data[i]["return_dates"],data[i]["returns"],data[i]["return_segments"])} for i in ids};rows=[]
 for ix,a in enumerate(ids):
  for b in ids[ix+1:]:
   days=sorted(set(maps[a])&set(maps[b]))
   if len(days)<150:continue
   xa=np.array([maps[a][d][0] for d in days]);xb=np.array([maps[b][d][0] for d in days]);sa=np.array([maps[a][d][1] for d in days]);sb=np.array([maps[b][d][1] for d in days])
   for lag in PAIRLAGS:
    if len(days)<=lag+50:continue
    # Positive direction: first series leads second by lag successive common observed dates.
    valid=(sa[:-lag]==sa[lag:])&(sb[:-lag]==sb[lag:])
    for direction,x,y in ((a+" leads "+b,xa[:-lag],xb[lag:]),(b+" leads "+a,xb[:-lag],xa[lag:])):
     xx=x[valid];yy=y[valid]
     rows.append(dict(pair=a+"|"+b,direction=direction,lag_common_observations=lag,n=len(xx),pearson=corr(xx,yy),spearman=rho(xx,yy)))
 write(out/"lead_lag.csv",rows);return rows
def _lagged_realized_volatility(x,window=63):
 """Volatility known before each aligned return; current return is excluded."""
 x=np.asarray(x,float)
 if len(x)<=window:return np.array([]),x[len(x):]
 rv=np.sqrt(sliding_window_view(x[:-1]*x[:-1],window).mean(axis=-1))
 return rv,x[window:]
def regimes(data,out):
 rows=[]
 for iid,s in data.items():
  x=s["returns"];seg=s["return_segments"]
  if s["group"]=="volume_proxy":continue
  for sid in np.unique(seg):
   z=x[seg==sid];w=63
   if len(z)<w+20:continue
   rv,aligned=_lagged_realized_volatility(z,w)
   if len(rv)!=len(aligned):raise RuntimeError(f"Lagged volatility alignment failed for {iid}, segment {sid}")
   cuts=np.quantile(rv,[.25,.75])
   for state,m in (("low",rv<=cuts[0]),("mid",(rv>cuts[0])&(rv<=cuts[1])),("high",rv>cuts[1])):
    v=aligned[m]
    if len(v)<20:continue
    rows.append(dict(instrument=iid,segment=int(sid),state=state,n=len(v),mean=v.mean(),median=np.median(v),std=v.std(ddof=1),positive=np.mean(v>0),q05=np.quantile(v,.05),q95=np.quantile(v,.95),mean_abs=np.mean(np.abs(v))))
 write(out/"volatility_states.csv",rows);return rows
