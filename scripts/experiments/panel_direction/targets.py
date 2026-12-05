import numpy as np
import pandas as pd

def build_targets(membership, prices, calendar, horizons=(5,20,60), min_coverage=0.80):
    """Fixed formation-date PIT cohort; equal-weight mean of valid adjusted-price returns."""
    if not 0 < min_coverage <= 1:
        raise ValueError("min_coverage must be in (0, 1].")
    m=membership.copy()
    m["tradedate"]=pd.to_datetime(m["tradedate"])
    m["secid"]=m["secid"].astype(str).str.upper()
    if m.duplicated(["tradedate","secid"]).any():
        raise ValueError("Duplicate PIT membership date/SECID rows.")
    positions={pd.Timestamp(d):i for i,d in enumerate(calendar)}
    rows=[]
    for date,cohort in m.groupby("tradedate",sort=True):
        date=pd.Timestamp(date)
        if date not in positions: continue
        pos=positions[date]
        names=[s for s in cohort.secid.tolist() if s in prices.columns]
        if not names: continue
        for h in horizons:
            end_pos=pos+int(h)
            if end_pos>=len(calendar): continue
            end_date=pd.Timestamp(calendar[end_pos])
            p0=prices.loc[date,names].astype(float)
            p1=prices.loc[end_date,names].astype(float)
            valid=p0.notna() & p1.notna() & p0.gt(0) & p1.gt(0)
            rets=p1[valid]/p0[valid]-1.0
            n_valid=int(valid.sum()); coverage=n_valid/len(names)
            value=float(rets.mean()) if coverage>=min_coverage and n_valid else np.nan
            rows.append({"date":date,"horizon":int(h),"target_date":end_date,
                "target_return":value,"label_up":int(value>0) if np.isfinite(value) else np.nan,
                "cohort_n":len(names),"valid_n":n_valid,"coverage":float(coverage)})
    out=pd.DataFrame(rows)
    if out.empty: raise RuntimeError("No target rows constructed.")
    out["label_up"]=out["label_up"].astype("Int64")
    return out.sort_values(["date","horizon"]).reset_index(drop=True)
