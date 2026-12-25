from __future__ import annotations

"""H-FP-008 frozen TEST + SIGNAL runner. Owner-run only; local inputs, read-only."""

import json
import math
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
MACRO_DB = ROOT / "data/gm_dataset/global_macro_working_processed.sqlite"
STOCK_DB = ROOT / "data/processed/moex_daily_adjusted.sqlite"
REPORT = ROOT / "docs/futures_psycho/HFP008_LEFT_TAIL_EXIT_PROBABILITY_REPORT.md"
MACHINE = ROOT / "data/futures_psycho/hfp008_left_tail_exit_probability_results.json"

EXPECTED_VERSION = "2026-12-14-mox-working-saturday-v5"
MACRO_IDS = ("IMOEX", "RGBI")
TICKERS = ("SBER", "GAZP", "LKOH", "ROSN", "NVTK")
BOARDS = ("TQBR", "EQBR")
BOARD_PRIORITY = {"TQBR": 0, "EQBR": 1}
SUSPENSION_START, SUSPENSION_END = "2022-02-28", "2022-03-23"

LEFT_TAIL_RETURN = -0.15
RV_QUANTILE = 0.30
LOOKBACK = 240
SHORT = 5
OOS_YEARS = 10
COOLDOWN = 5
PRIMARY_COST_BPS = 20.0
COST_GRID_BPS = (10.0, 20.0, 30.0, 50.0)
BOOT_REPS = 10_000
BLOCK = 5
MIN_EVENTS = 30
ALPHA = 0.05
SEED = 20261225


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    tmp.replace(path)


def ro(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"Required local database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def validate_unique_dates(frame: pd.DataFrame, label: str) -> None:
    if frame.empty:
        raise ValueError(f"No usable observations for {label}.")
    if frame["date"].isna().any() or frame["date"].duplicated().any():
        raise ValueError(f"{label} contains invalid or duplicate dates.")
    if not frame["close"].gt(0).all() or not np.isfinite(frame["close"]).all():
        raise ValueError(f"{label} contains non-positive or non-finite closes.")


def add_features(frame: pd.DataFrame, label: str) -> pd.DataFrame:
    """Causal features on each instrument's own observed-session calendar."""
    d = frame.sort_values("date").reset_index(drop=True).copy()
    validate_unique_dates(d, label)
    close = d["close"].astype(float)
    segment = d["segment"]

    r240 = close / close.shift(LOOKBACK) - 1.0
    same240 = segment.eq(segment.shift(LOOKBACK))
    d["r240"] = r240.where(same240)

    r5_recent = close / close.shift(SHORT) - 1.0
    r5_prev = close.shift(SHORT) / close.shift(2 * SHORT) - 1.0
    same_recent = segment.eq(segment.shift(SHORT))
    same_prev = segment.shift(SHORT).eq(segment.shift(2 * SHORT))
    d["r5_recent"] = r5_recent.where(same_recent)
    d["r5_prev"] = r5_prev.where(same_prev)

    log_ret = np.log(close).groupby(segment, sort=False).diff()
    rv = np.sqrt(
        log_ret.pow(2).groupby(segment, sort=False)
        .rolling(SHORT, min_periods=SHORT).sum()
        .reset_index(level=0, drop=True)
    )
    d["rv5"] = rv

    # Q30 of the prior 240 VALID RV5 observations; current RV5 is excluded.
    valid_rv = d.loc[d["rv5"].notna(), ["date", "rv5"]].copy()
    valid_rv["rv5_q30_prior240"] = (
        valid_rv["rv5"].rolling(LOOKBACK, min_periods=LOOKBACK)
        .quantile(RV_QUANTILE, interpolation="linear").shift(1)
    )
    d = d.merge(
        valid_rv[["date", "rv5_q30_prior240"]],
        on="date", how="left", validate="one_to_one"
    )
    d["left_tail"] = d["r240"].le(LEFT_TAIL_RETURN)
    d["slowing_decline"] = (
        d["r5_prev"].lt(0) & d["r5_recent"].lt(0)
        & d["r5_recent"].gt(d["r5_prev"])
    )
    d["low_volatility"] = (
        d["rv5"].notna() & d["rv5_q30_prior240"].notna()
        & d["rv5"].le(d["rv5_q30_prior240"])
    )
    return d


def load_macro() -> tuple[pd.DataFrame, dict]:
    with ro(MACRO_DB) as conn:
        tables = {
            r["name"] for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        if not {"metadata", "observations"}.issubset(tables):
            raise ValueError("Processed Global Macro DB schema changed.")
        metadata = dict(conn.execute("SELECT key,value FROM metadata").fetchall())
        if metadata.get("processing_version") != EXPECTED_VERSION:
            raise ValueError(
                f"Global Macro version mismatch: expected {EXPECTED_VERSION}, "
                f"got {metadata.get('processing_version')!r}."
            )
        required_metadata = {
            "generated_at_utc", "sample_upper_bound_inclusive",
            "source_inventory_fingerprint",
        }
        missing_metadata = required_metadata - metadata.keys()
        if missing_metadata:
            raise ValueError(
                f"Working Global Macro snapshot lacks refresh metadata: {sorted(missing_metadata)}. "
                "Run scripts/futures_psycho/dataset/refresh_working_dataset.py first."
            )
        try:
            snapshot_cutoff = pd.Timestamp(metadata["sample_upper_bound_inclusive"]).date()
            snapshot_generated = pd.Timestamp(metadata["generated_at_utc"])
            if snapshot_generated.tzinfo is None:
                snapshot_generated = snapshot_generated.tz_localize("UTC")
            snapshot_age_days = (
                datetime.now(timezone.utc) - snapshot_generated.to_pydatetime()
            ).total_seconds() / 86400.0
        except Exception as exc:
            raise ValueError(f"Invalid working snapshot freshness metadata: {exc}") from exc
        today = datetime.now().date()
        if (today - snapshot_cutoff).days > 7 or (snapshot_cutoff - today).days > 1:
            raise ValueError(
                f"Working Global Macro snapshot cutoff is {snapshot_cutoff}; "
                f"today is {today}. Snapshot cutoff must be within the last 7 days. "
                "Run scripts/futures_psycho/dataset/refresh_working_dataset.py first."
            )
        if snapshot_age_days < -1.0 or snapshot_age_days > 7.0:
            raise ValueError(
                f"Working Global Macro snapshot was generated {snapshot_age_days:.1f} days ago. "
                "Run scripts/futures_psycho/dataset/refresh_working_dataset.py first."
            )
        cols = {r["name"].lower() for r in conn.execute('PRAGMA table_info("observations")')}
        required = {"instrument_id", "observation_date", "close", "status", "continuity_segment"}
        if not required.issubset(cols):
            raise ValueError(f"observations missing columns: {sorted(required - cols)}")
        marks = ",".join("?" for _ in MACRO_IDS)
        raw = pd.read_sql_query(
            f"""SELECT instrument_id,observation_date,close,status,continuity_segment
                FROM observations WHERE instrument_id IN ({marks})
                ORDER BY instrument_id,observation_date""",
            conn, params=MACRO_IDS
        )

    raw["date"] = pd.to_datetime(raw["observation_date"], errors="coerce").dt.normalize()
    raw["close"] = pd.to_numeric(raw["close"], errors="coerce")
    raw["segment"] = pd.to_numeric(raw["continuity_segment"], errors="coerce")
    raw = raw.loc[
        raw["status"].eq("USABLE") & raw["date"].notna()
        & raw["close"].notna() & raw["close"].gt(0) & raw["segment"].notna()
    ].copy()

    series, meta = {}, {}
    for instrument_id in MACRO_IDS:
        d = raw.loc[raw["instrument_id"].eq(instrument_id), ["date", "close", "segment"]].copy()
        d["segment"] = d["segment"].astype(int)
        d = d.sort_values("date").reset_index(drop=True)
        validate_unique_dates(d, instrument_id)
        series[instrument_id] = add_features(d, instrument_id)
        latest_date = d["date"].max().date()
        source_age_days = (datetime.now().date() - latest_date).days
        if source_age_days < -1 or source_age_days > 7:
            raise ValueError(
                f"{instrument_id} latest usable source date is {latest_date} "
                f"({source_age_days} calendar days old). Refresh the working dataset "
                "with scripts/futures_psycho/dataset/refresh_working_dataset.py."
            )
        meta[instrument_id] = {
            "usable_rows": int(len(d)),
            "first_date": d["date"].min().date().isoformat(),
            "last_date": latest_date.isoformat(),
            "continuity_segments": int(d["segment"].nunique()),
            "source_age_calendar_days": source_age_days,
        }

    meta["database"] = str(MACRO_DB.relative_to(ROOT))
    meta["processing_version"] = metadata["processing_version"]
    meta["sample_upper_bound_inclusive"] = metadata["sample_upper_bound_inclusive"]
    meta["generated_at_utc"] = metadata["generated_at_utc"]
    meta["source_inventory_fingerprint"] = metadata["source_inventory_fingerprint"]
    return series, meta


def load_stocks() -> tuple[dict[str, pd.DataFrame], dict]:
    with ro(STOCK_DB) as conn:
        tables = {
            r["name"] for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        if "adjusted_daily_bars" not in tables:
            raise ValueError("Adjusted MOEX database lacks adjusted_daily_bars.")
        cols = {r["name"].lower() for r in conn.execute('PRAGMA table_info("adjusted_daily_bars")')}
        required = {"secid", "tradedate", "boardid", "adjusted_close"}
        if not required.issubset(cols):
            raise ValueError(f"adjusted_daily_bars missing columns: {sorted(required - cols)}")
        marks_t = ",".join("?" for _ in TICKERS)
        marks_b = ",".join("?" for _ in BOARDS)
        raw = pd.read_sql_query(
            f"""SELECT secid,tradedate,boardid,adjusted_close
                FROM adjusted_daily_bars
                WHERE UPPER(secid) IN ({marks_t})
                  AND UPPER(boardid) IN ({marks_b})
                ORDER BY tradedate,secid,boardid""",
            conn, params=(*TICKERS, *BOARDS)
        )
        calendar_raw = pd.read_sql_query(
            f"""SELECT DISTINCT tradedate FROM adjusted_daily_bars
                WHERE UPPER(boardid) IN ({marks_b}) ORDER BY tradedate""",
            conn, params=BOARDS
        )

    calendar_dates = pd.DatetimeIndex(
        pd.to_datetime(calendar_raw["tradedate"], errors="coerce").dropna().unique()
    ).sort_values()
    calendar_positions = {pd.Timestamp(d): i for i, d in enumerate(calendar_dates)}
    if len(calendar_positions) < 500:
        raise ValueError("Adjusted MOEX database has too few approved-board market-calendar dates.")

    raw["ticker"] = raw["secid"].astype(str).str.upper()
    raw["board"] = raw["boardid"].astype(str).str.upper()
    raw["date"] = pd.to_datetime(raw["tradedate"], errors="coerce").dt.normalize()
    raw["close"] = pd.to_numeric(raw["adjusted_close"], errors="coerce")
    raw = raw.loc[
        raw["date"].notna() & raw["close"].notna() & raw["close"].gt(0)
        & raw["board"].isin(BOARDS)
        & ~raw["date"].between(SUSPENSION_START, SUSPENSION_END)
    ].copy()
    raw["priority"] = raw["board"].map(BOARD_PRIORITY)
    raw = raw.sort_values(
        ["ticker", "date", "priority", "board"], kind="mergesort"
    ).drop_duplicates(["ticker", "date"], keep="first")

    output, meta = {}, {"database": str(STOCK_DB.relative_to(ROOT))}
    for ticker in TICKERS:
        d = raw.loc[raw["ticker"].eq(ticker), ["date", "close"]].copy()
        if d.empty:
            raise ValueError(f"No approved-board adjusted prices for {ticker}.")
        d = d.sort_values("date").reset_index(drop=True)
        # Match the established stock-panel calendar rule exactly:
        # a ticker return is continuous only when its prior usable close is
        # on the immediately preceding approved-board MOEX market session.
        positions = d["date"].map(calendar_positions)
        if positions.isna().any():
            raise ValueError(f"{ticker} contains dates absent from the approved-board market calendar.")
        segments, segment_id, previous_position = [], 0, None
        for position in positions.astype(int):
            if previous_position is not None and position != previous_position + 1:
                segment_id += 1
            segments.append(segment_id)
            previous_position = position
        d["segment"] = segments
        output[ticker] = add_features(d, ticker)
        meta[ticker] = {
            "usable_rows_after_board_dedup": int(len(d)),
            "first_date": d["date"].min().date().isoformat(),
            "last_date": d["date"].max().date().isoformat(),
            "board_rule": "TQBR priority; EQBR fallback; adjusted close; no forward-fill.",
        }
    return output, meta


def build_signal_panel(series: dict[str, pd.DataFrame]) -> pd.DataFrame:
    imoex = series["IMOEX"].copy()
    rgbi = series["RGBI"][["date", "close", "segment", "r5_recent"]].rename(
        columns={"close": "rgbi_close", "segment": "rgbi_segment", "r5_recent": "rgbi_r5"}
    )
    panel = imoex.merge(rgbi, on="date", how="inner", validate="one_to_one")
    panel["rgb_divergence"] = panel["r5_recent"].lt(0) & panel["rgbi_r5"].gt(0)
    panel["trigger"] = (
        panel["left_tail"] & panel["slowing_decline"]
        & panel["rgb_divergence"] & panel["low_volatility"]
    )
    panel["features_ready"] = (
        panel[["r240", "r5_prev", "r5_recent", "rv5", "rv5_q30_prior240", "rgbi_r5"]]
        .notna().all(axis=1)
    )
    return panel.sort_values("date").reset_index(drop=True)


def make_candidates(
    panel: pd.DataFrame, imoex: pd.DataFrame, mask: pd.Series,
    start_date: pd.Timestamp
) -> pd.DataFrame:
    """Build T-close signals, T+1 close entries, T+6 close exits, then cooldown."""
    idx = imoex.sort_values("date").reset_index(drop=True)
    dates = idx["date"].to_numpy(dtype="datetime64[ns]")
    closes = idx["close"].to_numpy(float)
    segments = idx["segment"].to_numpy(int)
    pos_by_date = {pd.Timestamp(d): i for i, d in enumerate(idx["date"])}
    selected = panel.loc[mask & panel["features_ready"] & panel["date"].ge(start_date)].copy()
    rows = []
    for row in selected.itertuples(index=False):
        signal_date = pd.Timestamp(row.date)
        t = pos_by_date.get(signal_date)
        if t is None:
            continue
        entry, exit_ = t + 1, t + 6
        if exit_ >= len(idx):
            continue
        if segments[entry] != segments[exit_]:
            continue
        rows.append({
            "signal_date": signal_date,
            "signal_pos": t,
            "entry_pos": entry,
            "exit_pos": exit_,
            "entry_date": pd.Timestamp(dates[entry]),
            "exit_date": pd.Timestamp(dates[exit_]),
            "gross_return": float(closes[exit_] / closes[entry] - 1.0),
        })
    if not rows:
        return pd.DataFrame(columns=[
            "signal_date","signal_pos","entry_pos","exit_pos","entry_date","exit_date","gross_return"
        ])
    candidates = pd.DataFrame(rows).sort_values("entry_pos").reset_index(drop=True)
    accepted, last_entry = [], None
    for candidate_idx, row in enumerate(candidates.itertuples(index=False)):
        if last_entry is not None and row.entry_pos <= last_entry + COOLDOWN:
            continue
        accepted.append(candidate_idx)
        last_entry = int(row.entry_pos)
    return candidates.loc[accepted].reset_index(drop=True)


def bootstrap_mean(values: np.ndarray, rng: np.random.Generator) -> dict:
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < MIN_EVENTS:
        return {"n": n, "mean": float(x.mean()) if n else None, "lower": None, "p": None, "status": "INSUFFICIENT_SAMPLE"}
    blocks = math.ceil(n / BLOCK)
    starts = rng.integers(0, n, size=(BOOT_REPS, blocks))
    ix = ((starts[:, :, None] + np.arange(BLOCK)[None, None, :]) % n).reshape(BOOT_REPS, -1)[:, :n]
    samples = x[ix].mean(axis=1)
    null = (x - x.mean())[ix].mean(axis=1)
    return {
        "n": int(n), "mean": float(x.mean()),
        "lower": float(np.quantile(samples, 0.05)),
        "p": float((1 + np.count_nonzero(null >= x.mean())) / (BOOT_REPS + 1)),
        "status": "OK",
    }


def bootstrap_excess(event: np.ndarray, benchmark: np.ndarray, rng: np.random.Generator) -> dict:
    x = np.asarray(event, dtype=float)
    b = np.asarray(benchmark, dtype=float)
    x, b = x[np.isfinite(x)], b[np.isfinite(b)]
    nx, nb = len(x), len(b)
    if nx < MIN_EVENTS or nb < MIN_EVENTS:
        return {
            "n": nx, "benchmark_n": nb,
            "mean": float(x.mean() - b.mean()) if nx and nb else None,
            "lower": None, "p": None, "status": "INSUFFICIENT_SAMPLE",
        }

    def draw(v: np.ndarray, n: int) -> np.ndarray:
        blocks = math.ceil(n / BLOCK)
        starts = rng.integers(0, n, size=(BOOT_REPS, blocks))
        ix = ((starts[:, :, None] + np.arange(BLOCK)[None, None, :]) % n).reshape(BOOT_REPS, -1)[:, :n]
        return v[ix].mean(axis=1)

    xs, bs = draw(x, nx), draw(b, nb)
    delta = xs - bs
    observed = float(x.mean() - b.mean())
    null = (xs - x.mean()) - (bs - b.mean())
    return {
        "n": nx, "benchmark_n": nb, "mean": observed,
        "lower": float(np.quantile(delta, 0.05)),
        "p": float((1 + np.count_nonzero(null >= observed)) / (BOOT_REPS + 1)),
        "status": "OK",
    }


def holm(values: list[float | None]) -> list[float]:
    p = [1.0 if v is None or not np.isfinite(v) else float(v) for v in values]
    order = sorted(range(len(p)), key=lambda i: p[i])
    adjusted, running = [1.0] * len(p), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p) - rank) * p[i]))
        adjusted[i] = running
    return adjusted


def evaluate(panel: pd.DataFrame, imoex: pd.DataFrame) -> dict:
    ready = panel.loc[panel["features_ready"]].copy().reset_index(drop=True)
    if len(ready) < 500:
        raise ValueError(f"Only {len(ready)} synchronized feature-ready dates; expected >=500.")
    latest_feature_date = pd.Timestamp(ready.iloc[-1]["date"])
    oos_start = latest_feature_date - pd.DateOffset(years=OOS_YEARS)
    oos_ready = ready.loc[ready["date"].ge(oos_start)]
    train_ready = ready.loc[ready["date"].lt(oos_start)]
    if train_ready.empty or len(oos_ready) < 500:
        raise ValueError(
            f"Insufficient history for a {OOS_YEARS}-calendar-year OOS window: "
            f"train={len(train_ready)}, oos={len(oos_ready)}."
        )

    # All three samples use the same OOS date boundary, exact entry/exit
    # convention, complete five-session target and independent 5-session cooldown.
    event = make_candidates(panel, imoex, panel["trigger"], oos_start)
    left_tail = make_candidates(panel, imoex, panel["left_tail"], oos_start)
    unconditional = make_candidates(panel, imoex, panel["features_ready"], oos_start)

    event_net = event["gross_return"].to_numpy(float) - PRIMARY_COST_BPS / 10000.0
    left_net = left_tail["gross_return"].to_numpy(float) - PRIMARY_COST_BPS / 10000.0
    unconditional_net = unconditional["gross_return"].to_numpy(float) - PRIMARY_COST_BPS / 10000.0

    rng = np.random.default_rng(SEED)
    cash_stat = bootstrap_mean(event_net, rng)
    unconditional_stat = bootstrap_excess(event_net, unconditional_net, rng)
    left_tail_stat = bootstrap_excess(event_net, left_net, rng)
    raw_p = [cash_stat["p"], unconditional_stat["p"], left_tail_stat["p"]]
    adjusted = holm(raw_p)
    for stat, p in zip((cash_stat, unconditional_stat, left_tail_stat), adjusted):
        stat["holm_p"] = p

    enough = (
        len(event) >= MIN_EVENTS
        and len(unconditional) >= MIN_EVENTS
        and len(left_tail) >= MIN_EVENTS
        and all(s["status"] == "OK" for s in (cash_stat, unconditional_stat, left_tail_stat))
    )
    gates = (
        cash_stat["mean"] is not None and cash_stat["mean"] > 0,
        cash_stat["lower"] is not None and cash_stat["lower"] > 0,
        cash_stat["holm_p"] <= ALPHA,
        unconditional_stat["mean"] is not None and unconditional_stat["mean"] > 0,
        unconditional_stat["lower"] is not None and unconditional_stat["lower"] > 0,
        unconditional_stat["holm_p"] <= ALPHA,
        left_tail_stat["mean"] is not None and left_tail_stat["mean"] > 0,
        left_tail_stat["lower"] is not None and left_tail_stat["lower"] > 0,
        left_tail_stat["holm_p"] <= ALPHA,
    )
    verdict = "INSUFFICIENT" if not enough else ("SURVIVED" if all(gates) else "KILLED")

    cost_sensitivity = {}
    for cost in COST_GRID_BPS:
        cost_sensitivity[str(int(cost))] = (
            float((event["gross_return"] - cost / 10000.0).mean()) if len(event) else None
        )

    return {
        "status": verdict,
        "oos_start": oos_start.date().isoformat(),
        "feature_ready_dates": int(len(ready)),
        "oos_calendar_years": OOS_YEARS,
        "oos_end": latest_feature_date.date().isoformat(),
        "train_feature_ready_dates": int(len(train_ready)),
        "oos_feature_ready_dates": int(len(oos_ready)),
        "cooldown_sessions": COOLDOWN,
        "primary_cost_bps_round_trip": PRIMARY_COST_BPS,
        "cost_sensitivity_bps": list(COST_GRID_BPS),
        "bootstrap_reps": BOOT_REPS,
        "block_length": BLOCK,
        "holm_family_size": 3,
        "samples": {
            "trigger_events": int(len(event)),
            "left_tail_baseline": int(len(left_tail)),
            "unconditional_long_baseline": int(len(unconditional)),
        },
        "statistics": {
            "net_event_vs_cash": cash_stat,
            "net_event_excess_vs_unconditional_long": unconditional_stat,
            "net_event_excess_vs_left_tail_baseline": left_tail_stat,
        },
        "cost_sensitivity_net_mean": cost_sensitivity,
        "oos_events": [
            {
                "signal_date": r.signal_date.date().isoformat(),
                "entry_date": r.entry_date.date().isoformat(),
                "exit_date": r.exit_date.date().isoformat(),
                "gross_return": float(r.gross_return),
                "net_return_20bps": float(r.gross_return - PRIMARY_COST_BPS / 10000.0),
            }
            for r in event.itertuples(index=False)
        ],
    }


def stock_diagnostics(
    stocks: dict[str, pd.DataFrame], events: pd.DataFrame, imoex: pd.DataFrame
) -> dict:
    if events.empty:
        return {ticker: {"event_rows": 0, "note": "No accepted OOS events."} for ticker in TICKERS}
    idx = imoex.sort_values("date").reset_index(drop=True)
    date_pos = {pd.Timestamp(d): i for i, d in enumerate(idx["date"])}
    result = {}
    for ticker, frame in stocks.items():
        by_date = frame.set_index("date")
        rows = []
        for event in events.itertuples(index=False):
            t = pd.Timestamp(event.signal_date)
            entry = pd.Timestamp(event.entry_date)
            exit_ = pd.Timestamp(event.exit_date)
            if t not in by_date.index:
                rows.append({"signal_date": t.date().isoformat(), "available": False})
                continue
            f = by_date.loc[t]
            item = {
                "signal_date": t.date().isoformat(),
                "available": True,
                "r240": float(f["r240"]) if pd.notna(f["r240"]) else None,
                "r5_prev": float(f["r5_prev"]) if pd.notna(f["r5_prev"]) else None,
                "r5_recent": float(f["r5_recent"]) if pd.notna(f["r5_recent"]) else None,
                "rv5": float(f["rv5"]) if pd.notna(f["rv5"]) else None,
            }
            if entry in by_date.index and exit_ in by_date.index:
                p0, p1 = float(by_date.loc[entry]["close"]), float(by_date.loc[exit_]["close"])
                item["forward_t1_to_t6_return"] = p1 / p0 - 1.0
            else:
                item["forward_t1_to_t6_return"] = None
            rows.append(item)
        available = [r for r in rows if r["available"]]
        forwards = [r["forward_t1_to_t6_return"] for r in rows if r.get("forward_t1_to_t6_return") is not None]
        result[ticker] = {
            "available_signal_dates": len(available),
            "forward_returns_available": len(forwards),
            "forward_mean": float(np.mean(forwards)) if forwards else None,
            "event_rows": rows,
        }
    return result


def current_signal(panel: pd.DataFrame, verdict: str, series: dict[str, pd.DataFrame]) -> dict:
    latest_dates = {k: v["date"].max().date().isoformat() for k, v in series.items()}
    latest_common = panel.loc[panel["features_ready"]].iloc[-1]
    source_dates = [pd.Timestamp(v["date"].max()) for v in series.values()]
    latest_source = max(source_dates)
    all_same = len(set(latest_dates.values())) == 1
    trigger = bool(latest_common["trigger"])
    age_days = (datetime.now(timezone.utc).date() - latest_source.date()).days
    if not all_same or pd.Timestamp(latest_common["date"]) != latest_source or age_days > 7:
        state = "NO_SIGNAL_STALE_OR_UNSYNCHRONIZED_INPUTS"
    elif verdict != "SURVIVED":
        state = "NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED"
    elif not trigger:
        state = "NO_CURRENT_TRIGGER"
    else:
        state = "PROXY_TRIGGER_PRESENT_NEXT_CLOSE_PENDING"
    return {
        "latest_source_dates": latest_dates,
        "latest_common_feature_date": pd.Timestamp(latest_common["date"]).date().isoformat(),
        "latest_data_age_calendar_days": age_days,
        "trigger_conditions_all_true": trigger,
        "hypothesis_status": verdict,
        "state": state,
        "execution_status": "BLOCKED_PROXY_ONLY_NOT_VERIFIED_MIX_FUTURES_PNL_OR_EXECUTABLE_SIGNAL",
    }


def fmt(value, digits=6) -> str:
    if value is None or not np.isfinite(value):
        return "NA"
    return f"{value:.{digits}f}"


def main() -> int:
    result = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "hypothesis": "H-FP-008 Left-Tail Exit Probability",
        "status": "BLOCKED",
    }
    try:
        series, macro_meta = load_macro()
        stocks, stock_meta = load_stocks()
        panel = build_signal_panel(series)
        test = evaluate(panel, series["IMOEX"])
        event_frame = pd.DataFrame(test["oos_events"])
        if not event_frame.empty:
            # Reconstruct typed dates for diagnostics; these are OOS event dates only.
            event_frame["signal_date"] = pd.to_datetime(event_frame["signal_date"])
            event_frame["entry_date"] = pd.to_datetime(event_frame["entry_date"])
            event_frame["exit_date"] = pd.to_datetime(event_frame["exit_date"])
        diagnostics = stock_diagnostics(stocks, event_frame, series["IMOEX"])
        signal = current_signal(panel, test["status"], series)

        feature_dates = panel.loc[panel["features_ready"], "date"]
        result.update({
            "status": test["status"],
            "data_sources": {"macro": macro_meta, "stocks": stock_meta},
            "coverage": {
                "exact_date_imoex_rgbi_overlap": int(len(panel)),
                "feature_ready_dates": int(len(feature_dates)),
                "first_feature_date": feature_dates.min().date().isoformat(),
                "last_feature_date": feature_dates.max().date().isoformat(),
                "macro_database": macro_meta["database"],
                "macro_snapshot_generated_at_utc": macro_meta["generated_at_utc"],
                "macro_snapshot_sample_upper_bound_inclusive": macro_meta["sample_upper_bound_inclusive"],
                "imoex_latest_source_date": macro_meta["IMOEX"]["last_date"],
                "rgbi_latest_source_date": macro_meta["RGBI"]["last_date"],
                "stock_diagnostics": "SBER/GAZP/LKOH/ROSN/NVTK; separate names only; no equal-weight basket or index contribution attribution.",
            },
            "test": test,
            "constituent_diagnostics": diagnostics,
            "current_signal": signal,
            "decision": (
                "H-FP-008 passed all frozen OOS proxy gates; this is not executable MIX futures PnL."
                if test["status"] == "SURVIVED"
                else f"H-FP-008 {test['status']}; no signal or trade."
            ),
        })
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["decision"] = "TEST/SIGNAL blocked by missing input or failed invariant. No proxy substitution."

    lines = [
        "# H-FP-008 — Left-Tail Exit Probability",
        "",
        f"- Generated UTC: {result['generated_at_utc']}",
        f"- Verdict: **{result['status']}**",
        "",
        "## Decision",
        result.get("decision", ""),
        "",
        "## Frozen design",
        "- All A/B/C/D conditions are simultaneous on signal date T; no sequence is required.",
        "- A: IMOEX trailing 240-observation simple return <= -15%; this is not drawdown from peak.",
        "- B: adjacent non-overlapping IMOEX five-observation returns both negative; recent return is less negative than previous.",
        "- C: IMOEX five-observation return < 0 and RGBI price-index five-observation return > 0; exact common signal date.",
        "- D: RV5 = sqrt(sum of five daily squared log returns); RV5 <= Q30 of prior 240 valid RV5 observations, current excluded, linear quantile.",
        "- Entry: next usable IMOEX close T+1; exit: IMOEX close T+6; one H5 holding period.",
        "- Diagnostic stocks: SBER, GAZP, LKOH, ROSN, NVTK separately; not a basket and not signal inputs.",
        f"- Chronological OOS: final {OOS_YEARS} calendar years, from {test['oos_start']} through {test['oos_end']}; earlier feature-ready dates are pre-OOS history.",
        f"- Five-session cooldown; primary round-trip cost {PRIMARY_COST_BPS:.0f} bps; sensitivities {COST_GRID_BPS}.",
        f"- Inference: {BOOT_REPS:,} circular moving-block bootstrap replications, block length {BLOCK}; Holm FWER 5% over three primary comparisons.",
        "- Baselines: net event return vs cash, cost-matched unconditional LONG IMOEX, and cost-matched left-tail-only IMOEX (A true).",
        f"- Survival: at least {MIN_EVENTS} events and observations in each comparison sample; all three positive mean/lower-95% bounds and Holm p <= {ALPHA}.",
        "",
    ]
    if result.get("coverage"):
        lines += ["## Coverage", ""]
        for k, v in result["coverage"].items():
            lines.append(f"- {k}: {v}")
        lines.append("")
    if result.get("test"):
        t = result["test"]
        lines += [
            "## OOS samples",
            "",
            f"- OOS start: {t['oos_start']}",
            f"- Feature-ready dates: {t['feature_ready_dates']}",
            f"- Trigger events after cooldown: {t['samples']['trigger_events']}",
            f"- Left-tail baseline after cooldown: {t['samples']['left_tail_baseline']}",
            f"- Unconditional baseline after cooldown: {t['samples']['unconditional_long_baseline']}",
            "",
            "## Primary results",
            "",
            "| Comparison | N event | N benchmark | Mean difference / net mean | One-sided L95 | Raw p | Holm p | Status |",
            "|---|---:|---:|---:|---:|---:|---:|---|",
        ]
        stats = t["statistics"]
        for label, key in [
            ("Net event vs cash", "net_event_vs_cash"),
            ("Net event excess vs unconditional LONG", "net_event_excess_vs_unconditional_long"),
            ("Net event excess vs left-tail baseline", "net_event_excess_vs_left_tail_baseline"),
        ]:
            s = stats[key]
            lines.append(
                f"| {label} | {s['n']} | {s.get('benchmark_n', '—')} | {fmt(s['mean'])} | "
                f"{fmt(s['lower'])} | {fmt(s['p'])} | {fmt(s['holm_p'])} | {s['status']} |"
            )
        lines += ["", "### Net mean cost sensitivity", ""]
        for cost, mean in t["cost_sensitivity_net_mean"].items():
            lines.append(f"- {cost} bps: {fmt(mean)}")
        lines += [
            "",
            "### OOS event rows",
            "",
            "| Signal T | Entry T+1 | Exit T+6 | Gross return | Net return (20 bps) |",
            "|---|---|---|---:|---:|",
        ]
        for r in t["oos_events"]:
            lines.append(
                f"| {r['signal_date']} | {r['entry_date']} | {r['exit_date']} | "
                f"{fmt(r['gross_return'])} | {fmt(r['net_return_20bps'])} |"
            )
    if result.get("constituent_diagnostics"):
        lines += ["", "## Five-stock diagnostics (not signal inputs)", ""]
        for ticker, d in result["constituent_diagnostics"].items():
            lines.append(
                f"- **{ticker}:** event-date observations {d.get('available_signal_dates', 0)}; "
                f"forward returns available {d.get('forward_returns_available', 0)}; "
                f"mean forward return {fmt(d.get('forward_mean'))}."
            )
    if result.get("current_signal"):
        lines += ["", "## Current proxy state", ""]
        for k, v in result["current_signal"].items():
            lines.append(f"- {k}: {v}")
    if result.get("error"):
        lines += ["", "## Blocked", "", result["error"]]
    lines += [
        "",
        "## Limitations",
        "- IMOEX and RGBI are index proxies, not MIX/RGBI futures PnL.",
        "- Adjusted MOEX stock prices do not reinvest cash dividends; five stocks are diagnostic only.",
        "- No point-in-time IMOEX constituent weights or contribution attribution are available in this test.",
        "- The -15% threshold is a fixed trailing return condition, not a percentile or drawdown-from-peak statistic.",
        "- Q30 is a pre-registered engineering choice, not an empirically optimized threshold.",
        "- Historical revisions/source corrections and exchange-session timestamp conventions are not reconstructed.",
        "- A surviving proxy result cannot authorize a trade; actual MIX contract mapping/history, current quote, spread, liquidity, margin, multiplier, execution and Portfolio Agent compatibility remain mandatory.",
        "- No post-result parameter changes or rescue variants are permitted.",
        "",
        "## Reproducibility",
        "",
        f"- Runner: {Path(__file__).resolve().relative_to(ROOT)}",
        f"- Human report: {REPORT.relative_to(ROOT)}",
        f"- Machine output (local/gitignored): {MACHINE.relative_to(ROOT)}",
        "- No network access, API keys, database mutation or additional user uploads.",
        "",
    ]
    atomic_write(MACHINE, json.dumps(result, ensure_ascii=False, indent=2, default=str) + "\n")
    atomic_write(REPORT, "\n".join(lines))
    print(f"Status: {result['status']}")
    if result.get("error"):
        print(result["error"], file=sys.stderr)
    print(f"Report: {REPORT.relative_to(ROOT)}")
    print(f"Machine output (local/gitignored): {MACHINE.relative_to(ROOT)}")
    if result.get("current_signal"):
        print(f"Proxy state: {result['current_signal'].get('state')}")
    return 1 if result["status"] == "BLOCKED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
