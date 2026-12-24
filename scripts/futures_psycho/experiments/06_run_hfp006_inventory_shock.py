from __future__ import annotations

"""H-FP-006 frozen TEST + SIGNAL runner. Owner-run only; no downloads or DB writes."""

import json, math, sqlite3, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
STOCKS = ROOT / "data/futures_psycho/us-crude-oil-stocks.csv"
YAHOO_DB = ROOT / "data/gm_dataset/global_macro.sqlite"
REPORT = ROOT / "docs/futures_psycho/HFP006_INVENTORY_SHOCK_REPORT.md"
MACHINE = ROOT / "data/futures_psycho/hfp006_inventory_shock_results.json"

STOCK_DATE, STOCK_LEVEL = "date", "crude_stocks_excl_spr"
INSTRUMENT, SYMBOL, TIMEFRAME = "BRENT_FUT_YAHOO", "BZ=F", "1d"
SEASONAL_YEARS, DAY_BAND, MIN_SEASONAL = 5, 14, 15
SCALE_LOOKBACK, MIN_SCALE, Z_TRIGGER = 260, 260, -1.0
COOLDOWN, HORIZONS = 5, (1, 2, 3, 4, 5)
OOS_FRACTION, COST_BPS = 0.30, 20.0
COST_GRID, BOOT_REPS, BLOCK = (10, 20, 30, 50), 10_000, 5
ALPHA, MIN_EVENTS, SEED = 0.05, 30, 260624


def atomic_write(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(value, encoding="utf-8")
    tmp.replace(path)


def ro(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"Missing local input: {path}")
    c = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA query_only=ON")
    return c


def load_stocks():
    d = pd.read_csv(STOCKS)
    if not {STOCK_DATE, STOCK_LEVEL}.issubset(d.columns):
        raise ValueError(f"Expected columns {STOCK_DATE}, {STOCK_LEVEL}; got {d.columns.tolist()}")
    d = d[[STOCK_DATE, STOCK_LEVEL]].copy()
    d[STOCK_DATE] = pd.to_datetime(d[STOCK_DATE], errors="coerce").dt.normalize()
    d[STOCK_LEVEL] = pd.to_numeric(d[STOCK_LEVEL], errors="coerce")
    if d.isna().any().any() or not d[STOCK_LEVEL].gt(0).all():
        raise ValueError("Inventory CSV contains invalid dates/values.")
    d = d.sort_values(STOCK_DATE).reset_index(drop=True)
    if d[STOCK_DATE].duplicated().any():
        raise ValueError("Duplicate inventory dates.")
    friday_share = float(d[STOCK_DATE].dt.weekday.eq(4).mean())
    if friday_share < 0.95:
        raise ValueError(f"Expected Friday week-ending dates; observed {friday_share:.1%}.")
    gaps = d[STOCK_DATE].diff().dt.days
    if gaps.dropna().lt(5).any():
        raise ValueError("Inventory dates contain sub-week intervals.")
    d["weekly_change"] = d[STOCK_LEVEL].diff()
    d.loc[gaps.gt(10), "weekly_change"] = np.nan
    meta = {
        "path": str(STOCKS.relative_to(ROOT)), "rows": len(d),
        "first_date": d[STOCK_DATE].min().date().isoformat(),
        "last_date": d[STOCK_DATE].max().date().isoformat(),
        "friday_date_share": friday_share, "long_week_gaps": int(gaps.gt(10).sum()),
        "level_unit": "thousand barrels, as supplied by the source",
    }
    return d, meta


def make_features(d):
    d = d.copy()
    dates, changes = d[STOCK_DATE].tolist(), d["weekly_change"].to_numpy(float)
    residual = np.full(len(d), np.nan)
    seasonal = np.full(len(d), np.nan)
    seasonal_n = np.zeros(len(d), dtype=int)
    scale = np.full(len(d), np.nan)
    z = np.full(len(d), np.nan)
    for i, current in enumerate(dates):
        if not np.isfinite(changes[i]):
            continue
        cutoff = current - pd.DateOffset(years=SEASONAL_YEARS)
        sample = []
        for j in range(i):
            if dates[j] < cutoff or not np.isfinite(changes[j]):
                continue
            delta = abs(dates[j].dayofyear - current.dayofyear)
            if min(delta, 366 - delta) <= DAY_BAND:
                sample.append(changes[j])
        seasonal_n[i] = len(sample)
        if len(sample) < MIN_SEASONAL:
            continue
        seasonal[i] = float(np.median(sample))
        residual[i] = changes[i] - seasonal[i]
        prior = residual[:i]
        prior = prior[np.isfinite(prior)][-SCALE_LOOKBACK:]
        if len(prior) < MIN_SCALE:
            continue
        med = float(np.median(prior))
        mad = float(np.median(np.abs(prior - med)))
        scale[i] = 1.4826 * mad
        if np.isfinite(scale[i]) and scale[i] > 0:
            z[i] = residual[i] / scale[i]
    d["seasonal_median_change"] = seasonal
    d["seasonal_observations"] = seasonal_n
    d["seasonal_residual"] = residual
    d["prior_260_mad_scale"] = scale
    d["inventory_shock_z"] = z
    d["trigger"] = pd.Series(z, index=d.index).le(Z_TRIGGER) & pd.Series(z, index=d.index).notna()
    # Weekly data ends Friday. Assume publication Wednesday (+5d), but enter
    # only at the following Friday close (+7d) to allow the usual holiday delay.
    d["assumed_release_date"] = d[STOCK_DATE] + pd.Timedelta(days=5)
    d["scheduled_entry_date"] = d[STOCK_DATE] + pd.Timedelta(days=7)
    return d


def load_yahoo():
    with ro(YAHOO_DB) as c:
        cols = {r["name"].lower() for r in c.execute('PRAGMA table_info("candles")')}
        required = {"instrument_id", "timeframe", "candle_time", "open", "high", "low", "close", "is_partial"}
        if not required.issubset(cols):
            raise ValueError(f"candles schema missing {sorted(required - cols)}")
        r = pd.read_sql_query(
            "SELECT candle_time,open,high,low,close,is_partial FROM candles "
            "WHERE instrument_id=? AND timeframe=? ORDER BY candle_time",
            c, params=(INSTRUMENT, TIMEFRAME))
        inst = c.execute(
            "SELECT source,source_symbol,description FROM instruments WHERE instrument_id=?",
            (INSTRUMENT,)).fetchone()
    if r.empty or inst is None:
        raise ValueError(f"No Yahoo instrument/history for {INSTRUMENT}.")
    if str(inst["source"]).lower() != "yahoo" or inst["source_symbol"] != SYMBOL:
        raise ValueError(f"Unexpected mapping: {dict(inst)}")
    r["date"] = pd.to_datetime(r["candle_time"], utc=True, errors="coerce").dt.tz_convert(None).dt.normalize()
    for col in ("open", "high", "low", "close", "is_partial"):
        r[col] = pd.to_numeric(r[col], errors="coerce")
    valid = (
        r["date"].notna() & r["is_partial"].eq(0)
        & r[["open","high","low","close"]].notna().all(axis=1)
        & r[["open","high","low","close"]].gt(0).all(axis=1)
        & r["high"].ge(r[["open","close","low"]].max(axis=1))
        & r["low"].le(r[["open","close","high"]].min(axis=1))
    )
    rejected = int((~valid).sum())
    r = r.loc[valid, ["date","open","high","low","close"]].sort_values("date").reset_index(drop=True)
    if r["date"].duplicated().any():
        raise ValueError("Duplicate usable Yahoo daily dates.")
    if len(r) < 300:
        raise ValueError(f"Too little valid Yahoo history: {len(r)} rows.")
    meta = {
        "database": str(YAHOO_DB.relative_to(ROOT)), "instrument_id": INSTRUMENT,
        "source_symbol": SYMBOL, "description": str(inst["description"]),
        "usable_rows": len(r), "rejected_partial_or_invalid_rows": rejected,
        "first_date": r["date"].min().date().isoformat(),
        "last_date": r["date"].max().date().isoformat(),
        "price_type": "Yahoo vendor continuous futures proxy, not spot or individual BR contract history",
        "timestamp_note": "Yahoo candle_time is stored as UTC date; original exchange session timezone is not retained.",
    }
    return r, meta


def boot_indices(n, rng):
    blocks = math.ceil(n / BLOCK)
    starts = rng.integers(0, n, size=(BOOT_REPS, blocks))
    return ((starts[:, :, None] + np.arange(BLOCK)[None, None, :]) % n).reshape(BOOT_REPS, -1)[:, :n]


def block_stat(x, rng):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < MIN_EVENTS:
        return {"n": n, "mean": float(x.mean()) if n else None, "lower": None, "p": None, "status": "INSUFFICIENT_SAMPLE"}
    idx = boot_indices(n, rng)
    b = x[idx].mean(axis=1)
    null = (x - x.mean())[idx].mean(axis=1)
    return {"n": n, "mean": float(x.mean()), "lower": float(np.quantile(b, .05)),
            "p": float((1 + np.count_nonzero(null >= x.mean())) / (BOOT_REPS + 1)), "status": "OK"}


def regression_stat(y, shock, initial, rng):
    y, shock, initial = map(lambda a: np.asarray(a, dtype=float), (y, shock, initial))
    ok = np.isfinite(y) & np.isfinite(shock) & np.isfinite(initial)
    y, shock, initial = y[ok], shock[ok], initial[ok]
    n = len(y)
    if n < MIN_EVENTS or np.std(shock) <= 1e-12:
        return {"n": n, "beta": None, "lower": None, "p": None, "status": "INSUFFICIENT_SAMPLE"}
    def fit(ix):
        X = np.column_stack([np.ones(len(ix)), shock[ix], initial[ix]])
        return float(np.linalg.lstsq(X, y[ix], rcond=None)[0][1])
    all_idx = np.arange(n)
    beta = fit(all_idx)
    idx = boot_indices(n, rng)
    b = np.array([fit(ix) for ix in idx])
    null = b - beta
    return {"n": n, "beta": beta, "lower": float(np.quantile(b, .05)),
            "p": float((1 + np.count_nonzero(null >= beta)) / (len(b) + 1)), "status": "OK"}


def holm(values):
    p = [1.0 if v is None or not np.isfinite(v) else float(v) for v in values]
    order = sorted(range(len(p)), key=lambda i: p[i])
    out, running = [1.0] * len(p), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p) - rank) * p[i]))
        out[i] = running
    return out


def build_events(f, y):
    dates, closes = y["date"].to_numpy(dtype="datetime64[ns]"), y["close"].to_numpy(float)
    events, last_pos = [], None
    for row in f.loc[f["trigger"]].itertuples(index=False):
        release = pd.Timestamp(row.assumed_release_date)
        scheduled = pd.Timestamp(row.scheduled_entry_date)
        pos = int(np.searchsorted(dates, np.datetime64(scheduled), side="left"))
        if pos >= len(y) or pos < 1:
            continue
        actual = pd.Timestamp(y.iloc[pos]["date"])
        if (actual - scheduled).days > 4:
            continue
        pre = int(np.searchsorted(dates, np.datetime64(release), side="left")) - 1
        if pre < 0 or pre >= pos:
            continue
        if last_pos is not None and pos <= last_pos + COOLDOWN:
            continue
        if pos + max(HORIZONS) >= len(y):
            continue
        rec = {
            "inventory_week": pd.Timestamp(row.date), "assumed_release_date": release,
            "scheduled_entry_date": scheduled, "entry_date": actual, "entry_pos": pos,
            "z": float(row.inventory_shock_z), "shock": float(-row.inventory_shock_z),
            "initial_reaction": float(closes[pos] / closes[pre] - 1),
            "inventory_change": float(row.weekly_change),
        }
        for h in HORIZONS:
            rec[f"gross_h{h}"] = float(closes[pos+h] / closes[pos] - 1)
        events.append(rec)
        last_pos = pos
    e = pd.DataFrame(events)
    if not e.empty:
        e = e.sort_values("entry_date").reset_index(drop=True)
    return e, {"trigger_observations": int(f["trigger"].sum()),
               "complete_non_overlapping_events": len(e),
               "entry_rule": "first usable Yahoo daily close on/after week-ending Friday + 7 calendar days"}


def run_test(events, yahoo, oos_start):
    oos = events.loc[events["inventory_week"].ge(oos_start)].copy() if len(events) else events.copy()
    closes = yahoo["close"].to_numpy(float)
    dates = yahoo["date"]
    rng, detail, raw_p = np.random.default_rng(SEED), {}, []
    for h in HORIZONS:
        gross = oos[f"gross_h{h}"].to_numpy(float) if len(oos) else np.array([])
        net = gross - COST_BPS / 10000
        benchmark = [closes[i+h]/closes[i]-1 for i in range(len(yahoo)-h)
                     if dates.iloc[i] >= oos_start]
        bench = float(np.mean(benchmark)) if benchmark else np.nan
        ns = block_stat(net, rng)
        excess = net - bench if np.isfinite(bench) else np.full(len(net), np.nan)
        es = block_stat(excess, rng)
        rs = regression_stat(
            net, oos["shock"].to_numpy(float) if len(oos) else np.array([]),
            oos["initial_reaction"].to_numpy(float) if len(oos) else np.array([]), rng)
        detail[f"H{h}"] = {
            "events": len(net), "gross_mean": float(gross.mean()) if len(gross) else None,
            "net_mean": ns["mean"], "net_lower": ns["lower"], "net_p": ns["p"], "net_status": ns["status"],
            "unconditional_mean": bench if np.isfinite(bench) else None,
            "excess_mean": float(excess.mean()) if len(excess) and np.isfinite(excess).all() else None,
            "excess_lower": es["lower"], "excess_p": es["p"], "excess_status": es["status"],
            "shock_beta_control_initial": rs["beta"], "shock_beta_lower": rs["lower"],
            "shock_beta_p": rs["p"], "regression_status": rs["status"],
            "cost_sensitivity": {str(c): float(np.mean(gross-c/10000)) if len(gross) else None for c in COST_GRID},
        }
        raw_p.extend([ns["p"], es["p"], rs["p"]])
    adj = holm(raw_p)
    for i, h in enumerate(HORIZONS):
        d = detail[f"H{h}"]
        d["net_holm_p"], d["excess_holm_p"], d["shock_holm_p"] = adj[3*i:3*i+3]
    enough = len(oos) >= MIN_EVENTS
    survived = enough
    for h in HORIZONS:
        d = detail[f"H{h}"]
        enough = enough and all(d[k] == "OK" for k in ("net_status","excess_status","regression_status"))
        gates = (
            d["net_mean"] is not None and d["net_mean"] > 0,
            d["net_lower"] is not None and d["net_lower"] > 0, d["net_holm_p"] <= ALPHA,
            d["excess_mean"] is not None and d["excess_mean"] > 0,
            d["excess_lower"] is not None and d["excess_lower"] > 0, d["excess_holm_p"] <= ALPHA,
            d["shock_beta_control_initial"] is not None and d["shock_beta_control_initial"] > 0,
            d["shock_beta_lower"] is not None and d["shock_beta_lower"] > 0, d["shock_holm_p"] <= ALPHA,
        )
        survived = survived and all(gates)
    return {
        "status": "INSUFFICIENT" if not enough else ("SURVIVED" if survived else "KILLED"),
        "oos_start_inventory_week": oos_start.date().isoformat(), "oos_events": len(oos),
        "primary_cost_bps_round_trip": COST_BPS, "cost_sensitivity_bps": list(COST_GRID),
        "bootstrap_reps": BOOT_REPS, "block_length": BLOCK, "holm_family_size": 15,
        "horizons": detail,
        "oos_event_rows": [{
            "inventory_week": r.inventory_week.date().isoformat(),
            "assumed_release_date": r.assumed_release_date.date().isoformat(),
            "entry_date": r.entry_date.date().isoformat(), "z": float(r.z),
            "initial_reaction": float(r.initial_reaction),
            **{f"H{h}": float(getattr(r, f"gross_h{h}")) for h in HORIZONS}
        } for r in oos.itertuples(index=False)]
    }


def signal_state(f, y, verdict):
    latest = pd.Timestamp(y["date"].max())
    eligible = f.loc[f["inventory_shock_z"].notna()]
    if eligible.empty:
        return {"as_of": latest.date().isoformat(), "state": "NO_SIGNAL_INSUFFICIENT_FEATURE_HISTORY"}
    r = eligible.iloc[-1]
    z = float(r["inventory_shock_z"])
    scheduled = pd.Timestamp(r["scheduled_entry_date"])
    yd = y["date"].to_numpy(dtype="datetime64[ns]")
    pos = int(np.searchsorted(yd, np.datetime64(scheduled), side="left"))
    actual = pd.Timestamp(y.iloc[pos]["date"]) if pos < len(y) else None
    trigger = z <= Z_TRIGGER
    inventory_age_days = (latest - pd.Timestamp(r[STOCK_DATE])).days
    if inventory_age_days > 14:
        state = "NO_SIGNAL_STALE_INVENTORY_INPUT"
    elif verdict != "SURVIVED":
        state = "NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED"
    elif not trigger:
        state = "NO_CURRENT_TRIGGER"
    elif actual is None or actual > latest:
        state = "TRIGGER_PENDING_CONSERVATIVE_FRIDAY_ENTRY"
    elif actual == latest:
        state = "PROXY_SIGNAL_AT_LATEST_CLOSE_REQUIRES_NARRATIVE_AND_PORTFOLIO_REVIEW"
    else:
        state = "TRIGGER_EXPIRED_NO_CHASE"
    return {
        "as_of_date": latest.date().isoformat(),
        "inventory_week": pd.Timestamp(r[STOCK_DATE]).date().isoformat(),
        "assumed_release_date": pd.Timestamp(r["assumed_release_date"]).date().isoformat(),
        "scheduled_entry_date": scheduled.date().isoformat(),
        "actual_yahoo_entry_date": actual.date().isoformat() if actual is not None else None,
        "weekly_inventory_change": float(r["weekly_change"]),
        "seasonal_median_change": float(r["seasonal_median_change"]),
        "inventory_shock_z": z, "trigger_z_le_minus_1": bool(trigger),
        "inventory_age_days": inventory_age_days,
        "hypothesis_status": verdict, "state": state,
        "execution_status": "BLOCKED_PROXY_ONLY_YAHOO_BZ_F_CONTINUOUS_SERIES_NOT_VERIFIED_FORTS_BR",
        "invalidation": "Z > -1, missing seasonal/MAD history, stale weekly data, or entry close already passed; never chase an expired trigger."
    }


def main():
    result = {"generated_at_utc": datetime.now(timezone.utc).isoformat(),
              "hypothesis": "H-FP-006 Inventory Shock Continuation", "status": "BLOCKED"}
    try:
        stocks, sm = load_stocks()
        f = make_features(stocks)
        yahoo, ym = load_yahoo()
        events, em = build_events(f, yahoo)
        split = min(int(len(f) * (1-OOS_FRACTION)), len(f)-1)
        oos_start = pd.Timestamp(f.iloc[split][STOCK_DATE])
        test = run_test(events, yahoo, oos_start)
        sig = signal_state(f, yahoo, test["status"])
        result.update({
            "status": test["status"], "inventory_data": sm, "brent_yahoo_data": ym,
            "event_construction": em,
            "feature_diagnostics": {"valid_z_observations": int(f["inventory_shock_z"].notna().sum()),
                                    "trigger_observations": int(f["trigger"].sum()),
                                    "latest_inventory_week": f.iloc[-1][STOCK_DATE].date().isoformat()},
            "test": test, "current_signal": sig,
            "decision": ("Proxy hypothesis survived frozen OOS gates; this is not an executable FORTS BR signal."
                         if test["status"] == "SURVIVED" else f"H-FP-006 {test['status']}; no signal or trade.")
        })
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["decision"] = "TEST/SIGNAL blocked by missing input or failed invariant. No proxy substitution."

    lines = [
        "# H-FP-006 — Inventory Shock Continuation", "",
        f"- Generated UTC: {result['generated_at_utc']}",
        f"- Verdict: **{result['status']}**", "", "## Decision",
        result.get("decision", ""), "", "## Frozen design",
        f"- Trigger: seasonal-adjusted inventory shock Z <= {Z_TRIGGER}.",
        f"- Seasonal median: prior {SEASONAL_YEARS} years, calendar week ±{DAY_BAND} days; minimum {MIN_SEASONAL} observations.",
        f"- Scale: 1.4826 × MAD of prior {SCALE_LOOKBACK} weekly residuals; current residual excluded.",
        "- Calendar timing: assumed Wednesday publication = week-ending Friday +5d; conservative entry = following Friday close (+7d). Actual WPSR dates are not parsed.",
        "- Initial reaction control: return from last Yahoo close before assumed Wednesday through conservative Friday entry close.",
        "- H1–H5: next 1–5 usable Yahoo daily closes after entry; five-session cooldown.",
        f"- OOS: final {OOS_FRACTION:.0%} of weekly inventory observations; primary round-trip cost {COST_BPS:.0f} bps; sensitivities {COST_GRID}.",
        f"- Inference: {BOOT_REPS:,} circular block bootstrap, block length {BLOCK}; Holm FWER 5% over 15 tests.",
        "- Survival at every horizon: positive net mean and lower bound; positive excess vs unconditional Yahoo Brent holding and lower bound; positive inventory-shock slope controlling initial reaction; all adjusted p <= 0.05.",
    ]
    for key in ("inventory_data","brent_yahoo_data","event_construction","feature_diagnostics"):
        if result.get(key):
            lines += ["", f"## {key}"] + [f"- {k}: {v}" for k,v in result[key].items()]
    lines += ["", "## OOS results"]
    if result.get("test",{}).get("horizons"):
        lines += [
            "| Horizon | N | Gross | Net | Net L95 | Net Holm | Benchmark | Excess | Excess L95 | Excess Holm | Shock beta | Beta L95 | Beta Holm |",
            "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"
        ]
        for h,d in result["test"]["horizons"].items():
            fnum=lambda x: "NA" if x is None else f"{x:.6f}"
            lines.append("| " + " | ".join([h,str(d["events"]),fnum(d["gross_mean"]),fnum(d["net_mean"]),
                fnum(d["net_lower"]),fnum(d["net_holm_p"]),fnum(d["unconditional_mean"]),
                fnum(d["excess_mean"]),fnum(d["excess_lower"]),fnum(d["excess_holm_p"]),
                fnum(d["shock_beta_control_initial"]),fnum(d["shock_beta_lower"]),fnum(d["shock_holm_p"])]) + " |")
        lines += ["", "### Cost sensitivity"]
        for h,d in result["test"]["horizons"].items():
            lines.append(f"- {h}: " + ", ".join(f"{c} bps={v:.6f}" for c,v in d["cost_sensitivity"].items()))
        lines += ["", "### OOS event rows", "",
                  "| Inventory week | Assumed release | Entry | Z | Initial move | H1 | H2 | H3 | H4 | H5 |",
                  "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for r in result["test"]["oos_event_rows"]:
            lines.append(f"| {r['inventory_week']} | {r['assumed_release_date']} | {r['entry_date']} | {r['z']:.3f} | {r['initial_reaction']:.5f} | " +
                         " | ".join(f"{r['H'+str(h)]:.5f}" for h in HORIZONS) + " |")
    elif result.get("error"):
        lines.append(f"- Blocked: {result['error']}")
    lines += ["", "## Current signal"]
    if result.get("current_signal"):
        lines += [f"- {k}: {v}" for k,v in result["current_signal"].items()]
    else:
        lines.append("- Unavailable.")
    lines += [
        "", "## Limitations",
        "- Inventory CSV is current history, not point-in-time vintages; revisions can create look-ahead bias.",
        "- Calendar publication date is an approximation. Friday entry is conservative for normal Wednesday/Thursday releases but does not reproduce every exceptional delay.",
        "- Yahoo BZ=F is a vendor continuous-futures series, not spot or verified individual BR contract history; stitching/roll behavior is not independently audited here.",
        "- Yahoo daily labels are UTC dates without original exchange-session metadata; date alignment is approximate.",
        "- This is proxy research, not FORTS BR PnL. Any survivor still requires actual contract/specification, quote, spread, liquidity, margin and Portfolio Agent checks.",
        "- KILLED/INSUFFICIENT results cannot be rescued by post-result parameter changes.",
        "", "## Reproducibility",
        f"- Runner: {Path(__file__).resolve().relative_to(ROOT)}",
        f"- Human report: {REPORT.relative_to(ROOT)}",
        f"- Machine output (local/gitignored): {MACHINE.relative_to(ROOT)}",
        "- No network access, API key, source database mutation or extra input upload.",
        ""
    ]
    atomic_write(MACHINE, json.dumps(result, ensure_ascii=False, indent=2, default=str) + "\n")
    atomic_write(REPORT, "\n".join(lines))
    print(f"Status: {result['status']}")
    if result.get("error"):
        print(result["error"], file=sys.stderr)
    print(f"Report: {REPORT.relative_to(ROOT)}")
    print(f"Machine output (local/gitignored): {MACHINE.relative_to(ROOT)}")
    if result.get("current_signal"):
        s=result["current_signal"]
        print(f"Signal: {s.get('state')} | as_of={s.get('as_of_date')} | Z={s.get('inventory_shock_z')}")
        print(f"Execution: {s.get('execution_status')}")
    return 1 if result["status"] == "BLOCKED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
