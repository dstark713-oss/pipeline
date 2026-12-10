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
    return "| "+" | ".join(head)+" |\n| "+" | ".join(["---"]*len(head))+" |\n"+"\n".join("| "+" | ".join(str(x).replace("|","\\\\|") for x in row)+" |" for row in rows)

def run(input_dir=DEFAULT_INPUT, report=DEFAULT_REPORT):
    d = Path(input_dir)
    dist = read_csv(d / "distribution.csv")
    temporal = read_csv(d / "temporal.csv")
    rolling = read_csv(d / "rolling_states.csv")
    acf = read_csv(d / "dependence.csv")
    cross = read_csv(d / "cross_asset.csv")
    lag = read_csv(d / "lead_lag.csv")
    states = read_csv(d / "volatility_states.csv")
    tmap = {r["instrument"]: r for r in temporal}
    lines = [
        "# EDA compact analytical digest", "",
        "Generated UTC: " + datetime.now(timezone.utc).isoformat(), "",
        "Automated descriptive navigation aid. Not inference, alpha validation or causality. Correlations are unadjusted for multiple testing and temporal dependence.", "",
        "## Coverage", "",
        f"Priced/market series: {len(dist)} (volume-proxy instruments are intentionally excluded); cross-asset rows: {len(cross)}; lead/lag rows: {len(lag)}.", "",
        mdtable(["Instrument","Group","N","First","Last","Mean","SD","Skew","Ex.kurtosis","Positive"],
            [[r.get("instrument"),r.get("group"),r.get("n"),tmap.get(r.get("instrument"),{}).get("first","NA"),tmap.get(r.get("instrument"),{}).get("last","NA"),f(val(r,"mean"),6),f(val(r,"std"),6),f(val(r,"skew")),f(val(r,"excess_kurtosis")),f(val(r,"positive"),3)] for r in sorted(dist,key=lambda z:z.get("instrument",""))]), "",
        "## Distribution / tails", "",
        "Highest excess kurtosis (descriptive flags, not automatic outlier removal):", "",
        mdtable(["Instrument","N","Ex.kurt","Skew","q01","q99",">|3SD|"],
            [[r.get("instrument"),r.get("n"),f(val(r,"excess_kurtosis")),f(val(r,"skew")),f(val(r,"q01"),6),f(val(r,"q99"),6),f(val(r,"abs_gt_3sd"))] for r in sorted([x for x in dist if val(x,"excess_kurtosis") is not None],key=lambda x:val(x,"excess_kurtosis"),reverse=True)[:15]]), "",
        "Largest absolute skew:", "",
        mdtable(["Instrument","Skew","Ex.kurt","q05","q95"],
            [[r.get("instrument"),f(val(r,"skew")),f(val(r,"excess_kurtosis")),f(val(r,"q05"),6),f(val(r,"q95"),6)] for r in sorted([x for x in dist if val(x,"skew") is not None],key=lambda x:abs(val(x,"skew")),reverse=True)[:12]]), "",
        "## Temporal stability", "",
        "First/second half SD ratio; extreme ratios can occur if one half SD is near zero:", ""
    ]
    ratios = []
    for r in temporal:
        x,y = val(r,"std_first_half"),val(r,"std_second_half")
        if x is not None and y is not None:
            ratios.append((r,max(x,y)/max(min(x,y),1e-15)))
    ratios.sort(key=lambda z:z[1],reverse=True)
    lines += [
        mdtable(["Instrument","N","SD1","SD2","Ratio","Mean1","Mean2"],
            [[r.get("instrument"),r.get("n"),f(val(r,"std_first_half"),6),f(val(r,"std_second_half"),6),f(q,2),f(val(r,"mean_first_half"),6),f(val(r,"mean_second_half"),6)] for r,q in ratios[:15]]), "",
        "Rolling volatility (overlapping windows are dependent; Segment is the processed continuity segment):", "",
        mdtable(["Instrument","Segment","Window","Windows","Median","q10","q90","Max"],
            [[r.get("instrument"),r.get("segment"),r.get("window"),r.get("n_windows"),f(val(r,"median"),6),f(val(r,"q10"),6),f(val(r,"q90"),6),f(val(r,"max"),6)] for r in sorted([x for x in rolling if x.get("metric")=="volatility"],key=lambda x:(x.get("instrument",""),int(x.get("segment",0)),int(x.get("window",0))))]), "",
        "## Serial dependence", "",
        "Largest absolute return ACF:", "",
        mdtable(["Instrument","Lag","N","ACF"],[[r.get("instrument"),r.get("lag"),r.get("n_pairs"),f(val(r,"acf"))] for r in ranked([x for x in acf if x.get("transform")=="return"],"acf",20)]), "",
        "Largest positive ACF of absolute returns:", "",
        mdtable(["Instrument","Lag","N","ACF |r|"],[[r.get("instrument"),r.get("lag"),r.get("n_pairs"),f(val(r,"acf"))] for r in sorted([x for x in acf if x.get("transform")=="absolute" and val(x,"acf") is not None],key=lambda x:val(x,"acf"),reverse=True)[:20]]), "",
        "Largest positive squared-return ACF:", "",
        mdtable(["Instrument","Lag","N","ACF r²"],[[r.get("instrument"),r.get("lag"),r.get("n_pairs"),f(val(r,"acf"))] for r in sorted([x for x in acf if x.get("transform")=="squared" and val(x,"acf") is not None],key=lambda x:val(x,"acf"),reverse=True)[:15]]), "",
        "## Cross-asset dependence", "",
        "Largest absolute unconditional Spearman, exact matching return intervals:", "",
        mdtable(["Pair","N","Pearson","Spearman"],[[r.get("a")+" ↔ "+r.get("b"),r.get("n"),f(val(r,"pearson")),f(val(r,"spearman"))] for r in ranked([x for x in cross if x.get("condition")=="all"],"spearman",30)]), "",
        "High-|A| vs low-|A| conditional Spearman contrasts:", ""
    ]
    lookup = {(r.get("a"),r.get("b"),r.get("condition")):r for r in cross}
    deltas = []
    for (a,b,condition),hi in lookup.items():
        if condition == "a_abs_high":
            lo = lookup.get((a,b,"a_abs_low"))
            if lo and val(hi,"spearman") is not None and val(lo,"spearman") is not None:
                deltas.append((a,b,hi,lo,val(hi,"spearman")-val(lo,"spearman")))
    deltas.sort(key=lambda z:abs(z[4]),reverse=True)
    lines += [
        mdtable(["A","B","N high","rho high","rho low","Delta rho"],[[a,b,hi.get("n"),f(val(hi,"spearman")),f(val(lo,"spearman")),f(delta)] for a,b,hi,lo,delta in deltas[:25]]), "",
        "## Lead/lag scan", "",
        "Lag is successive common observations, not a universal session/calendar duration. Extensive pair/lags search means these are exploratory candidates only.", "",
        mdtable(["Direction","Lag","N","Pearson","Spearman"],[[r.get("direction"),r.get("lag_common_observations"),r.get("n"),f(val(r,"pearson")),f(val(r,"spearman"))] for r in ranked(lag,"spearman",35)]), "",
        "## Volatility-state contrasts", "",
        "Volatility state for return t uses only the preceding 63 returns; the return being classified is excluded. Quantile thresholds are full-sample retrospective within each continuity segment, not PIT thresholds. High-minus-low SD contrasts by segment:", ""
    ]
    grouped = defaultdict(dict)
    for r in states:
        grouped[(r.get("instrument"),r.get("segment"))][r.get("state")] = r
    contrasts = []
    for (iid,segment),g in grouped.items():
        if "low" in g and "high" in g:
            lo,hi = g["low"],g["high"]
            contrasts.append((iid,segment,lo,hi,(val(hi,"std") or 0)-(val(lo,"std") or 0)))
    contrasts.sort(key=lambda z:z[4],reverse=True)
    lines += [
        mdtable(["Instrument","Segment","N low","N high","SD low","SD high","Delta SD","Mean|r| low","Mean|r| high"],
            [[i,s,lo.get("n"),hi.get("n"),f(val(lo,"std"),6),f(val(hi,"std"),6),f(delta,6),f(val(lo,"mean_abs"),6),f(val(hi,"mean_abs"),6)] for i,s,lo,hi,delta in contrasts[:25]]), "",
        "## Interpretation / handoff", "",
        "- Digest is a map for inspection, not an investable-edge ranking.",
        "- No p-values, multiple-testing correction, OOS validation, causal identification, costs, fitted models or portfolio construction.",
        "- ACF of |r| or r² can motivate conditional-risk models, not directional alpha.",
        "- Cross-asset/lead-lag correlations can reflect common drivers, calendars, dependence and selection; not causal evidence.",
        "- State thresholds are full-sample retrospective; recalibrate inside training folds before live use.",
        "- Convert a small economically motivated subset into Stage-5 hypotheses, then PIT timing, baselines, dependence-aware inference, multiplicity controls and temporal validation. No brute-force fishing.", "",
        "## Inputs", ""
    ]
    lines += ["- " + name for name in ["distribution.csv","temporal.csv","rolling_states.csv","dependence.csv","cross_asset.csv","lead_lag.csv","volatility_states.csv"]]
    report = Path(report)
    report.parent.mkdir(parents=True,exist_ok=True)
    report.write_text("\n".join(lines)+"\n",encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description="Build analytical digest from EDA CSV artifacts")
    p.add_argument("--input-dir",default=str(DEFAULT_INPUT)); p.add_argument("--report",default=str(DEFAULT_REPORT)); a=p.parse_args()
    print("Digest written:",run(a.input_dir,a.report))
if __name__=="__main__": main()
