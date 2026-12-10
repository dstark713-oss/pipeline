from __future__ import annotations
import argparse, csv
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_INPUT = ROOT / "data/gm_dataset/eda"
DEFAULT_REPORT = ROOT / "docs/research/global_macro_trading/reports/eda/eda_for_review.md"

def read_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Run the EDA atlas first.")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def val(r,k):
    try:
        x=float(r.get(k,""))
        return x if x==x and abs(x)!=float("inf") else None
    except (TypeError,ValueError): return None

def f(x,d=4): return "NA" if x is None else f"{x:.{d}f}"

def ranked(rows,key,n=15,min_n=100):
    rows=[r for r in rows if val(r,key) is not None and (val(r,"n") or val(r,"n_pairs") or 0)>=min_n]
    return sorted(rows,key=lambda r:abs(val(r,key)),reverse=True)[:n]

def mdtable(head,rows):
    return "| "+" | ".join(head)+" |\\n| "+" | ".join(["---"]*len(head))+" |\\n"+"\\n".join("| "+" | ".join(str(x).replace("|","\\\\|") for x in row)+" |" for row in rows)

def run(input_dir=DEFAULT_INPUT, report=DEFAULT_REPORT):
    d=Path(input_dir)
    dist=read_csv(d/"distribution.csv"); temporal=read_csv(d/"temporal.csv")
    roll=read_csv(d/"rolling_states.csv"); acf=read_csv(d/"dependence.csv")
    cross=read_csv(d/"cross_asset.csv"); lag=read_csv(d/"lead_lag.csv")
    states=read_csv(d/"volatility_states.csv")
    tmap={r["instrument"]:r for r in temporal}
    L=["# EDA compact analytical digest (review handoff)","",
       "Generated UTC: "+datetime.now(timezone.utc).isoformat(),"",
       "Automated descriptive digest, not inference, alpha validation, causality or a substitute for source rows. Correlations are unadjusted for multiple testing and temporal dependence.","",
       "## Coverage","",
       f"Series: {len(dist)}; exact-interval cross-asset rows: {len(cross)}; lead/lag rows: {len(lag)}.","",
       mdtable(["Instrument","Group","N","First","Last","Mean","SD","Skew","Excess kurtosis","Positive"],
       [[r.get("instrument"),r.get("group"),r.get("n"),tmap.get(r.get("instrument"),{}).get("first","NA"),tmap.get(r.get("instrument"),{}).get("last","NA"),f(val(r,"mean"),6),f(val(r,"std"),6),f(val(r,"skew")),f(val(r,"excess_kurtosis")),f(val(r,"positive"),3)] for r in sorted(dist,key=lambda z:z.get("instrument",""))]),"",
       "## Distribution and tail flags","",
       "Highest excess kurtosis; flags warrant characterization, not automatic outlier removal:","",
       mdtable(["Instrument","N","Ex.kurt","Skew","q01","q99",">|3SD|"],[[r.get("instrument"),r.get("n"),f(val(r,"excess_kurtosis")),f(val(r,"skew")),f(val(r,"q01"),6),f(val(r,"q99"),6),f(val(r,"abs_gt_3sd"))] for r in sorted([x for x in dist if val(x,"excess_kurtosis") is not None],key=lambda x:val(x,"excess_kurtosis"),reverse=True)[:15]),"",
       "Largest absolute skew:","",
       mdtable(["Instrument","Skew","Ex.kurt","q05","q95"],[[r.get("instrument"),f(val(r,"skew")),f(val(r,"excess_kurtosis")),f(val(r,"q05"),6),f(val(r,"q95"),6)] for r in ranked(dist,"skew",12,0)]),"",
       "## Temporal stability","",
       "First/second half volatility ratio. Ratios can explode when one half SD is near zero:",""]
    ratios=[]
    for r in temporal:
        a,b=val(r,"std_first_half"),val(r,"std_second_half")
        if a is not None and b is not None: ratios.append((r,max(a,b)/max(min(a,b),1e-15)))
    ratios.sort(key=lambda z:z[1],reverse=True)
    L += [mdtable(["Instrument","N","SD1","SD2","Ratio","Mean1","Mean2"],[[r.get("instrument"),r.get("n"),f(val(r,"std_first_half"),6),f(val(r,"std_second_half"),6),f(q,2),f(val(r,"mean_first_half"),6),f(val(r,"mean_second_half"),6)] for r,q in ratios[:15]),"",
       "Rolling volatility summaries (overlapping windows are dependent):","",
       mdtable(["Instrument","Window","Windows","Median","q10","q90","Max"],[[r.get("instrument"),r.get("window"),r.get("n_windows"),f(val(r,"median"),6),f(val(r,"q10"),6),f(val(r,"q90"),6),f(val(r,"max"),6)] for r in sorted([x for x in roll if x.get("metric")=="volatility"],key=lambda x:(x.get("instrument",""),int(x.get("window",0))))]),"",
       "## Serial dependence","",
       "Largest absolute return ACF:","",
       mdtable(["Instrument","Lag","N","ACF"],[[r.get("instrument"),r.get("lag"),r.get("n_pairs"),f(val(r,"acf"))] for r in ranked([x for x in acf if x.get("transform")=="return","acf",20)]),"",
       "Largest positive ACF of absolute returns, volatility clustering candidates:","",
       mdtable(["Instrument","Lag","N","ACF |r|"],[[r.get("instrument"),r.get("lag"),r.get("n_pairs"),f(val(r,"acf"))] for r in sorted([x for x in acf if x.get("transform")=="absolute" and val(x,"acf") is not None],key=lambda x:val(x,"acf"),reverse=True)[:20]]),"",
       "Largest positive squared-return ACF:","",
       mdtable(["Instrument","Lag","N","ACF r²"],[[r.get("instrument"),r.get("lag"),r.get("n_pairs"),f(val(r,"acf"))] for r in sorted([x for x in acf if x.get("transform")=="squared" and val(x,"acf") is not None],key=lambda x:val(x,"acf"),reverse=True)[:15]]),"",
       "## Cross-asset dependence","",
       "Largest absolute unconditional Spearman, exact matching start/end return intervals:","",
       mdtable(["Pair","N","Pearson","Spearman"],[[r.get("a")+" ↔ "+r.get("b"),r.get("n"),f(val(r,"pearson")),f(val(r,"spearman"))] for r in ranked([x for x in cross if x.get("condition")=="all"],"spearman",30)]),"",
       "Change in Spearman between conditioning asset's high-|return| and low-|return| quartiles:",""]
    lookup={(r.get("a"),r.get("b"),r.get("condition")):r for r in cross}; deltas=[]
    for (a,b,c),hi in lookup.items():
        if c=="a_abs_high":
            lo=lookup.get((a,b,"a_abs_low"))
            if lo and val(hi,"spearman") is not None and val(lo,"spearman") is not None: deltas.append((a,b,hi,lo,val(hi,"spearman")-val(lo,"spearman")))
    deltas.sort(key=lambda x:abs(x[4]),reverse=True)
    L += [mdtable(["A","B","N hi","rho hi","rho low","Delta rho"],[[a,b,hi.get("n"),f(val(hi,"spearman")),f(val(lo,"spearman")),f(delta)] for a,b,hi,lo,delta in deltas[:25]]),"",
       "## Lead/lag scan","",
       "Top absolute Spearman over tested lag grid. Lag counts successive common observed intervals, not a universal session/calendar duration. Multiple-search and dependence risks are substantial.","",
       mdtable(["Direction","Lag common obs","N","Pearson","Spearman"],[[r.get("direction"),r.get("lag_common_observations"),r.get("n"),f(val(r,"pearson")),f(val(r,"spearman"))] for r in ranked(lag,"spearman",35)]),"",
       "## Volatility-state contrasts","",
       "Full-sample retrospective states, not PIT thresholds. Largest high-minus-low SD contrasts by segment:",""]
    groups=defaultdict(dict)
    for r in states: groups[(r.get("instrument"),r.get("segment"))][r.get("state")]=r
    diffs=[]
    for (iid,seg),g in groups.items():
        if "low" in g and "high" in g:
            lo,hi=g["low"],g["high"]; diffs.append((iid,seg,lo,hi,(val(hi,"std") or 0)-(val(lo,"std") or 0)))
    diffs.sort(key=lambda x:x[4],reverse=True)
    L += [mdtable(["Instrument","Segment","N low","N high","SD low","SD high","Delta SD","Mean|r| low","Mean|r| high"],[[i,s,lo.get("n"),hi.get("n"),f(val(lo,"std"),6),f(val(hi,"std"),6),f(delta,6),f(val(lo,"mean_abs"),6),f(val(hi,"mean_abs"),6)] for i,s,lo,hi,delta in diffs[:25]),"",
       "## Interpretive limits / handoff","",
       "- Digest is a map for inspection, not a ranked list of investable edges.",
       "- No p-values, multiple-testing correction, OOS validation, causal identification, costs, fitted models or portfolio construction.",
       "- High ACF of |r| or r² motivates conditional-risk investigation, not directional alpha.",
       "- Cross-asset/lead-lag correlations may reflect common drivers, overlapping intervals, calendar structure or persistence; not causal evidence.",
       "- State thresholds are full-sample retrospective and must be recalibrated inside training folds before any live use.",
       "- Convert only a small economically motivated subset into Stage-5 hypotheses; then PIT timing, baselines, dependence-aware inference, multiple-testing controls and temporal validation. No brute-force parameter fishing.","",
       "## Inputs",""]
    L += ["- "+name for name in ["distribution.csv","temporal.csv","rolling_states.csv","dependence.csv","cross_asset.csv","lead_lag.csv","volatility_states.csv"]]
    report=Path(report); report.parent.mkdir(parents=True,exist_ok=True); report.write_text("\\n".join(L)+"\\n",encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description="Build analytical digest from EDA CSV artifacts")
    p.add_argument("--input-dir",default=str(DEFAULT_INPUT)); p.add_argument("--report",default=str(DEFAULT_REPORT)); a=p.parse_args()
    print("Digest written:",run(a.input_dir,a.report))
if __name__=="__main__": main()
