from __future__ import annotations

"""H-FP-007 Oil-FX Transmission: frozen owner-run TEST + proxy SIGNAL.

Reads existing raw Global Macro daily candles in read-only mode. No downloads,
database writes, futures reconstruction, or actual FORTS execution claims.
"""

import json
import math
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DB = ROOT / "data/gm_dataset/global_macro.sqlite"
REPORT = ROOT / "docs/futures_psycho/HFP007_OIL_FX_TRANSMISSION_REPORT.md"
MACHINE = ROOT / "data/futures_psycho/hfp007_oil_fx_transmission_results.json"

INSTRUMENTS = {
    "BRENT_FUT_YAHOO": {"source": "yahoo", "symbol": "BZ=F", "role": "oil"},
    "CNYRUB_TOM": {"source": "moex", "symbol": "CNYRUB_TOM", "role": "fx"},
    "IMOEX": {"source": "moex", "symbol": "IMOEX", "role": "target"},
}
TIMEFRAME = "1d"
LOOKBACK = 5
ZSCORE_WINDOW = 252
ZSCORE_MIN = 126
OOS_FRACTION = 0.30
HORIZONS = (1, 2, 3, 4, 5)
COOLDOWN = 5
PRIMARY_COST_BPS = 20.0
COST_GRID_BPS = (10.0, 20.0, 30.0, 50.0)
BOOT_REPS = 10_000
BLOCK = 5
MIN_EVENTS = 30
MIN_TRAIN = 252
ALPHA = 0.05
SEED = 20261225

# MOEX working Saturdays retained by the existing Futures Psycho data policy.
WORKING_SATURDAYS = {
    "2016-02-20", "2018-04-28", "2018-06-09", "2018-12-29",
    "2021-02-20", "2024-04-27", "2024-11-02", "2024-12-28",
    "2025-11-01",
}


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    tmp.replace(path)


def readonly_connection(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise FileNotFoundError(f"Required existing local database not found: {path}")
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


def validate_source(source: str, symbol: str, expected: dict, instrument_id: str) -> None:
    source_l = str(source).strip().lower()
    symbol_s = str(symbol).strip()
    if expected["source"] == "yahoo":
        if source_l != "yahoo" or symbol_s != expected["symbol"]:
            raise ValueError(
                f"Unexpected {instrument_id} mapping: source={source!r}, symbol={symbol_s!r}; "
                f"expected yahoo/{expected['symbol']}."
            )
    else:
        if "moex" not in source_l or symbol_s != expected["symbol"]:
            raise ValueError(
                f"Unexpected {instrument_id} mapping: source={source!r}, symbol={symbol_s!r}; "
                f"expected a MOEX source and symbol {expected['symbol']}."
            )


def load_series() -> tuple[dict[str, pd.DataFrame], dict]:
    with readonly_connection(DB) as conn:
        candle_cols = {
            str(r["name"]).lower()
            for r in conn.execute('PRAGMA table_info("candles")').fetchall()
        }
        required = {
            "instrument_id", "timeframe", "candle_time", "open", "high",
            "low", "close", "is_partial",
        }
        if not required.issubset(candle_cols):
            raise ValueError(f"candles schema missing: {sorted(required - candle_cols)}")

        inst_cols = {
            str(r["name"]).lower()
            for r in conn.execute('PRAGMA table_info("instruments")').fetchall()
        }
        if not {"instrument_id", "source", "source_symbol"}.issubset(inst_cols):
            raise ValueError("instruments metadata schema lacks instrument_id/source/source_symbol.")

        loaded, metadata = {}, {}
        for instrument_id, expected in INSTRUMENTS.items():
            inst = conn.execute(
                "SELECT source, source_symbol, description FROM instruments WHERE instrument_id=?",
                (instrument_id,),
            ).fetchone()
            if inst is None:
                raise ValueError(f"Instrument metadata missing: {instrument_id}")
            validate_source(inst["source"], inst["source_symbol"], expected, instrument_id)

            raw = pd.read_sql_query(
                """
                SELECT candle_time, open, high, low, close, is_partial
                FROM candles
                WHERE instrument_id=? AND timeframe=?
                ORDER BY candle_time
                """,
                conn,
                params=(instrument_id, TIMEFRAME),
            )
            if raw.empty:
                raise ValueError(f"No daily candles for {instrument_id}.")

            raw["date"] = pd.to_datetime(raw["candle_time"], utc=True, errors="coerce").dt.tz_convert(None).dt.normalize()
            for col in ("open", "high", "low", "close", "is_partial"):
                raw[col] = pd.to_numeric(raw[col], errors="coerce")
            valid_ohlc = (
                raw["date"].notna()
                & raw["is_partial"].eq(0)
                & raw[["open", "high", "low", "close"]].notna().all(axis=1)
                & raw[["open", "high", "low", "close"]].gt(0).all(axis=1)
                & raw["high"].ge(raw[["open", "close", "low"]].max(axis=1))
                & raw["low"].le(raw[["open", "close", "high"]].min(axis=1))
            )
            rejected_ohlc = int((~valid_ohlc).sum())
            raw = raw.loc[valid_ohlc, ["date", "open", "high", "low", "close"]].copy()

            if expected["source"] == "moex":
                weekend = raw["date"].dt.weekday.ge(5)
                working_sat = raw["date"].dt.strftime("%Y-%m-%d").isin(WORKING_SATURDAYS)
                raw = raw.loc[~weekend | working_sat].copy()

            raw = raw.sort_values("date").reset_index(drop=True)
            if raw["date"].duplicated().any():
                raise ValueError(f"Duplicate usable daily dates for {instrument_id}.")
            if len(raw) < 400:
                raise ValueError(f"Insufficient usable history for {instrument_id}: {len(raw)} rows.")

            # A >4-calendar-day gap starts a new continuity segment. No return
            # is calculated across a long interruption or invalid-bar break.
            gap = raw["date"].diff().dt.days
            raw["segment"] = gap.gt(4).cumsum().astype(int)
            raw["log_close"] = np.log(raw["close"])
            raw["ret5"] = raw.groupby("segment", sort=False)["log_close"].diff(LOOKBACK)

            # Causal standardization: only prior observations enter mean/std.
            prior = raw["ret5"].shift(1)
            raw["roll_mean"] = prior.rolling(ZSCORE_WINDOW, min_periods=ZSCORE_MIN).mean()
            raw["roll_std"] = prior.rolling(ZSCORE_WINDOW, min_periods=ZSCORE_MIN).std(ddof=1)
            raw["z5"] = (raw["ret5"] - raw["roll_mean"]) / raw["roll_std"].replace(0, np.nan)

            loaded[instrument_id] = raw[["date", "close", "ret5", "z5", "segment"]].copy()
            metadata[instrument_id] = {
                "source": str(inst["source"]),
                "source_symbol": str(inst["source_symbol"]),
                "description": str(inst["description"]),
                "usable_rows": int(len(raw)),
                "rejected_partial_or_invalid_rows": rejected_ohlc,
                "first_date": raw["date"].min().date().isoformat(),
                "last_date": raw["date"].max().date().isoformat(),
                "continuity_segments": int(raw["segment"].nunique()),
                "price_boundary": (
                    "Yahoo vendor continuous-futures proxy; not verified BR contract history."
                    if expected["source"] == "yahoo"
                    else "MOEX daily underlying/index/FX proxy; not a FORTS futures price."
                ),
            }

    return loaded, metadata


def build_panel(series: dict[str, pd.DataFrame]) -> pd.DataFrame:
    oil = series["BRENT_FUT_YAHOO"].rename(
        columns={"close": "brent_close", "ret5": "brent_ret5", "z5": "brent_z5", "segment": "brent_segment"}
    )
    fx = series["CNYRUB_TOM"].rename(
        columns={"close": "fx_close", "ret5": "fx_ret5", "z5": "fx_z5", "segment": "fx_segment"}
    )
    idx = series["IMOEX"].rename(
        columns={"close": "imoex_close", "ret5": "imoex_ret5", "z5": "imoex_z5", "segment": "imoex_segment"}
    )
    panel = oil.merge(fx, on="date", how="inner", validate="one_to_one")
    panel = panel.merge(idx, on="date", how="inner", validate="one_to_one")
    panel = panel.sort_values("date").reset_index(drop=True)

    # The hypothesized channel is specifically simultaneous oil appreciation
    # and CNY/RUB appreciation (RUB weakening), not the symmetric negative quadrant.
    positive_quadrant = panel["brent_ret5"].gt(0) & panel["fx_ret5"].gt(0)
    panel["interaction"] = np.where(
        positive_quadrant,
        panel["brent_z5"].clip(lower=0) * panel["fx_z5"].clip(lower=0),
        0.0,
    )
    panel.loc[
        panel[["brent_ret5", "fx_ret5", "brent_z5", "fx_z5", "imoex_ret5"]].isna().any(axis=1),
        "interaction",
    ] = np.nan

    # Targets are forward IMOEX returns from the signal-date close to the
    # close after H subsequent usable IMOEX observations.
    idx_dates = series["IMOEX"]["date"].reset_index(drop=True)
    idx_close = series["IMOEX"]["close"].reset_index(drop=True)
    idx_segment = series["IMOEX"]["segment"].reset_index(drop=True)
    lookup = pd.DataFrame({"date": idx_dates}).drop_duplicates("date").reset_index(drop=True)
    lookup["imoex_pos"] = np.arange(len(lookup))
    position_map = dict(zip(lookup["date"], lookup["imoex_pos"]))
    panel["imoex_pos"] = panel["date"].map(position_map)
    for h in HORIZONS:
        end_close = idx_close.shift(-h)
        end_segment = idx_segment.shift(-h)
        target = end_close / idx_close - 1.0
        target.loc[idx_segment.ne(end_segment)] = np.nan
        panel[f"fwd_h{h}"] = panel["imoex_pos"].map(target)
    return panel


def design_matrix(frame: pd.DataFrame, include_interaction: bool) -> np.ndarray:
    cols = ["brent_z5", "fx_z5", "imoex_z5"]
    if include_interaction:
        cols.append("interaction")
    return np.column_stack([np.ones(len(frame)), frame[cols].to_numpy(dtype=float)])


def fit_predict(train: pd.DataFrame, test: pd.DataFrame, horizon: int) -> dict:
    target = f"fwd_h{horizon}"
    train = train.dropna(subset=["brent_z5", "fx_z5", "imoex_z5", "interaction", target]).copy()
    test = test.dropna(subset=["brent_z5", "fx_z5", "imoex_z5", "interaction", target]).copy()
    if len(train) < MIN_TRAIN or len(test) < 30:
        return {"status": "INSUFFICIENT_SAMPLE", "train_n": len(train), "oos_n": len(test)}

    y_train = train[target].to_numpy(float)
    y_test = test[target].to_numpy(float)
    x_full = design_matrix(train, True)
    x_reduced = design_matrix(train, False)
    beta_full = np.linalg.lstsq(x_full, y_train, rcond=None)[0]
    beta_reduced = np.linalg.lstsq(x_reduced, y_train, rcond=None)[0]
    pred_full = design_matrix(test, True) @ beta_full
    pred_reduced = design_matrix(test, False) @ beta_reduced
    improvement = (y_test - pred_reduced) ** 2 - (y_test - pred_full) ** 2
    return {
        "status": "OK",
        "train_n": int(len(train)),
        "oos_n": int(len(test)),
        "interaction_beta_train": float(beta_full[-1]),
        "mse_reduced_oos": float(np.mean((y_test - pred_reduced) ** 2)),
        "mse_full_oos": float(np.mean((y_test - pred_full) ** 2)),
        "oos_loss_improvement": improvement,
        "oos_dates": test["date"].reset_index(drop=True),
        "oos_frame": test.reset_index(drop=True),
    }


def bootstrap_mean(values: np.ndarray, rng: np.random.Generator) -> dict:
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < MIN_EVENTS:
        return {"n": n, "mean": float(x.mean()) if n else None, "lower": None, "p": None, "status": "INSUFFICIENT_SAMPLE"}
    blocks = math.ceil(n / BLOCK)
    starts = rng.integers(0, n, size=(BOOT_REPS, blocks))
    indices = ((starts[:, :, None] + np.arange(BLOCK)[None, None, :]) % n).reshape(BOOT_REPS, -1)[:, :n]
    samples = x[indices].mean(axis=1)
    null = (x - x.mean())[indices].mean(axis=1)
    return {
        "n": int(n),
        "mean": float(x.mean()),
        "lower": float(np.quantile(samples, 0.05)),
        "p": float((1 + np.count_nonzero(null >= x.mean())) / (BOOT_REPS + 1)),
        "status": "OK",
    }


def bootstrap_improvement(values: np.ndarray, rng: np.random.Generator) -> dict:
    # Same circular moving-block inference, applied to paired daily OOS loss differences.
    return bootstrap_mean(values, rng)


def bootstrap_excess(event_values: np.ndarray, benchmark_values: np.ndarray, rng: np.random.Generator) -> dict:
    """Two-sample circular block bootstrap; includes uncertainty in both means."""
    x = np.asarray(event_values, dtype=float)
    b = np.asarray(benchmark_values, dtype=float)
    x, b = x[np.isfinite(x)], b[np.isfinite(b)]
    nx, nb = len(x), len(b)
    if nx < MIN_EVENTS or nb < MIN_EVENTS:
        return {
            "n": int(nx), "benchmark_n": int(nb),
            "mean": float(x.mean() - b.mean()) if nx and nb else None,
            "lower": None, "p": None, "status": "INSUFFICIENT_SAMPLE",
        }

    def draw_blocks(values: np.ndarray, n: int) -> np.ndarray:
        blocks = math.ceil(n / BLOCK)
        starts = rng.integers(0, n, size=(BOOT_REPS, blocks))
        indices = ((starts[:, :, None] + np.arange(BLOCK)[None, None, :]) % n).reshape(BOOT_REPS, -1)[:, :n]
        return values[indices].mean(axis=1)

    event_samples = draw_blocks(x, nx)
    benchmark_samples = draw_blocks(b, nb)
    differences = event_samples - benchmark_samples
    observed = float(x.mean() - b.mean())
    null = (event_samples - x.mean()) - (benchmark_samples - b.mean())
    return {
        "n": int(nx), "benchmark_n": int(nb),
        "mean": observed,
        "lower": float(np.quantile(differences, 0.05)),
        "p": float((1 + np.count_nonzero(null >= observed)) / (BOOT_REPS + 1)),
        "status": "OK",
    }


def holm(p_values: list[float | None]) -> list[float]:
    p = [1.0 if v is None or not np.isfinite(v) else float(v) for v in p_values]
    order = sorted(range(len(p)), key=lambda i: p[i])
    adjusted, running = [1.0] * len(p), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p) - rank) * p[i]))
        adjusted[i] = running
    return adjusted


def build_events(panel: pd.DataFrame, oos_start: pd.Timestamp, imoex: pd.DataFrame) -> pd.DataFrame:
    events = []
    last_entry_pos = None
    imoex = imoex.sort_values("date").reset_index(drop=True).copy()
    close_by_pos = pd.Series(imoex["close"].to_numpy(float), index=np.arange(len(imoex)))
    date_by_pos = pd.Series(imoex["date"].to_numpy(), index=np.arange(len(imoex)))
    segment_by_pos = pd.Series(imoex["segment"].to_numpy(), index=np.arange(len(imoex)))
    valid = panel.loc[panel["date"].ge(oos_start)].reset_index(drop=True)
    # Signal is known at date-t close; entry is the next usable IMOEX close.
    for i, row in enumerate(valid.itertuples(index=False)):
        trigger = (
            np.isfinite(row.interaction)
            and row.brent_ret5 > 0
            and row.fx_ret5 > 0
            and row.brent_z5 > 0
            and row.fx_z5 > 0
        )
        if not trigger:
            continue
        entry_pos = int(row.imoex_pos) + 1
        if last_entry_pos is not None and entry_pos <= last_entry_pos + COOLDOWN:
            continue
        if entry_pos + max(HORIZONS) >= len(imoex):
            continue
        # Event returns must not bridge a broken IMOEX continuity segment.
        if segment_by_pos.loc[entry_pos + max(HORIZONS)] != segment_by_pos.loc[entry_pos]:
            continue
        events.append({
            "signal_date": pd.Timestamp(row.date),
            "entry_pos": entry_pos,
            "entry_date": pd.Timestamp(date_by_pos.loc[entry_pos]),
            "brent_ret5": float(row.brent_ret5),
            "fx_ret5": float(row.fx_ret5),
            "brent_z5": float(row.brent_z5),
            "fx_z5": float(row.fx_z5),
            "interaction": float(row.interaction),
        })
        last_entry_pos = entry_pos

    if not events:
        return pd.DataFrame()
    out = pd.DataFrame(events)
    for h in HORIZONS:
        out[f"gross_h{h}"] = [
            float(close_by_pos.loc[p + h] / close_by_pos.loc[p] - 1.0)
            for p in out["entry_pos"]
        ]
    return out


def evaluate(panel: pd.DataFrame, imoex: pd.DataFrame) -> dict:
    full_panel = panel.sort_values("date").reset_index(drop=True).copy()
    feature_panel = full_panel.dropna(
        subset=["brent_z5", "fx_z5", "imoex_z5", "interaction"]
    ).copy().reset_index(drop=True)
    if len(feature_panel) < 600:
        raise ValueError(f"Too few synchronized feature observations: {len(feature_panel)}.")

    split = int(len(feature_panel) * (1.0 - OOS_FRACTION))
    if split <= MIN_TRAIN + max(HORIZONS) or split >= len(feature_panel) - max(HORIZONS):
        raise ValueError("Chronological train/OOS split leaves insufficient observations.")
    oos_start = pd.Timestamp(feature_panel.iloc[split]["date"])
    oos_start_imoex_pos = int(feature_panel.iloc[split]["imoex_pos"])
    rng = np.random.default_rng(SEED)
    details, raw_p = {}, []

    for h in HORIZONS:
        # Purge by the actual IMOEX target calendar, not by the sparser
        # synchronized-feature row count. No training target may reach OOS.
        train = feature_panel.iloc[:split].loc[
            feature_panel.iloc[:split]["imoex_pos"] + h < oos_start_imoex_pos
        ].copy()
        test = feature_panel.iloc[split:].copy()
        model = fit_predict(train, test, h)
        if model["status"] != "OK":
            details[f"H{h}"] = model
            raw_p.extend([None, None, None])
            continue

        loss_stat = bootstrap_improvement(model["oos_loss_improvement"], rng)
        details[f"H{h}"] = {
            "status": "OK",
            "train_n": model["train_n"],
            "oos_n": model["oos_n"],
            "interaction_beta_train": model["interaction_beta_train"],
            "mse_reduced_oos": model["mse_reduced_oos"],
            "mse_full_oos": model["mse_full_oos"],
            "oos_loss_improvement_mean": loss_stat["mean"],
            "oos_loss_improvement_lower_95": loss_stat["lower"],
            "oos_loss_improvement_p": loss_stat["p"],
            "_loss_status": loss_stat["status"],
        }
        raw_p.extend([None, None, loss_stat["p"]])

    events = build_events(full_panel, oos_start, imoex)
    for h in HORIZONS:
        d = details[f"H{h}"]
        if d["status"] != "OK":
            raw_p[3 * (h - 1)] = None
            raw_p[3 * (h - 1) + 1] = None
            continue
        gross = events[f"gross_h{h}"].to_numpy(float) if len(events) else np.array([])
        net = gross - PRIMARY_COST_BPS / 10000.0
        # Benchmark is the unconditional IMOEX return over every OOS entry
        # date eligible for the same horizon, with the same assumed round-trip cost.
        imoex_sorted = imoex.sort_values("date").reset_index(drop=True)
        close_by_pos = pd.Series(imoex_sorted["close"].to_numpy(float), index=np.arange(len(imoex_sorted)))
        all_entry_positions = np.flatnonzero(imoex_sorted["date"].ge(oos_start).to_numpy())
        imoex_segments = imoex_sorted["segment"].to_numpy()
        benchmark_values = [
            float(close_by_pos.loc[p + h] / close_by_pos.loc[p] - 1.0)
            for p in all_entry_positions
            if p + h in close_by_pos.index and imoex_segments[p + h] == imoex_segments[p]
        ]
        benchmark_gross = float(np.mean(benchmark_values)) if benchmark_values else None
        benchmark_net = benchmark_gross - PRIMARY_COST_BPS / 10000.0 if benchmark_gross is not None else None
        net_stat = bootstrap_mean(net, rng)
        benchmark_net_values = np.asarray(benchmark_values, dtype=float) - PRIMARY_COST_BPS / 10000.0
        excess_stat = bootstrap_excess(net, benchmark_net_values, rng)
        details[f"H{h}"].update({
            "event_n": int(len(events)),
            "gross_mean": float(gross.mean()) if len(gross) else None,
            "net_mean": net_stat["mean"],
            "net_lower_95": net_stat["lower"],
            "net_p": net_stat["p"],
            "net_status": net_stat["status"],
            "unconditional_gross_mean": benchmark_gross,
            "unconditional_net_mean": benchmark_net,
            "net_excess_mean": excess_stat["mean"],
            "net_excess_lower_95": excess_stat["lower"],
            "net_excess_p": excess_stat["p"],
            "excess_status": excess_stat["status"],
            "benchmark_n": excess_stat.get("benchmark_n"),
            "cost_sensitivity_net_mean": {
                str(int(c)): float(np.mean(gross - c / 10000.0)) if len(gross) else None
                for c in COST_GRID_BPS
            },
        })
        raw_p[3 * (h - 1)] = net_stat["p"]
        raw_p[3 * (h - 1) + 1] = excess_stat["p"]

    adjusted = holm(raw_p)
    for h in HORIZONS:
        d = details[f"H{h}"]
        d["net_holm_p"] = adjusted[3 * (h - 1)]
        d["excess_holm_p"] = adjusted[3 * (h - 1) + 1]
        d["forecast_improvement_holm_p"] = adjusted[3 * (h - 1) + 2]

    enough = len(events) >= MIN_EVENTS
    survived = enough
    for h in HORIZONS:
        d = details[f"H{h}"]
        if d["status"] != "OK":
            enough = False
            survived = False
            continue
        if d.get("net_status") != "OK" or d.get("excess_status") != "OK" or d.get("_loss_status") != "OK":
            enough = False
            survived = False
            continue
        gates = (
            d["interaction_beta_train"] > 0,
            d["oos_loss_improvement_mean"] > 0,
            d["oos_loss_improvement_lower_95"] is not None and d["oos_loss_improvement_lower_95"] > 0,
            d["forecast_improvement_holm_p"] <= ALPHA,
            d["net_mean"] is not None and d["net_mean"] > 0,
            d["net_lower_95"] is not None and d["net_lower_95"] > 0,
            d["net_holm_p"] <= ALPHA,
            d["net_excess_mean"] is not None and d["net_excess_mean"] > 0,
            d["net_excess_lower_95"] is not None and d["net_excess_lower_95"] > 0,
            d["excess_holm_p"] <= ALPHA,
        )
        survived = survived and all(gates)

    verdict = "INSUFFICIENT" if not enough else ("SURVIVED" if survived else "KILLED")
    return {
        "status": verdict,
        "oos_start": oos_start.date().isoformat(),
        "synchronized_feature_observations": int(len(panel)),
        "train_fraction": 1.0 - OOS_FRACTION,
        "oos_fraction": OOS_FRACTION,
        "events": int(len(events)),
        "primary_cost_bps_round_trip": PRIMARY_COST_BPS,
        "cost_sensitivity_bps": list(COST_GRID_BPS),
        "bootstrap_reps": BOOT_REPS,
        "block_length": BLOCK,
        "holm_family_size": 15,
        "horizons": details,
        "oos_event_rows": [
            {
                "signal_date": r.signal_date.date().isoformat(),
                "entry_date": r.entry_date.date().isoformat(),
                "brent_ret5": float(r.brent_ret5),
                "fx_ret5": float(r.fx_ret5),
                "brent_z5": float(r.brent_z5),
                "fx_z5": float(r.fx_z5),
                **{f"H{h}": float(getattr(r, f"gross_h{h}")) for h in HORIZONS},
            }
            for r in events.itertuples(index=False)
        ],
    }


def current_signal(panel: pd.DataFrame, verdict: str, series: dict[str, pd.DataFrame]) -> dict:
    latest_dates = {
        key: frame["date"].max().date().isoformat()
        for key, frame in series.items()
    }
    latest = panel.dropna(subset=["brent_z5", "fx_z5", "imoex_z5", "interaction"]).iloc[-1]
    synchronized = len(set(latest_dates.values())) == 1 and pd.Timestamp(latest["date"]).date().isoformat() == latest_dates["IMOEX"]
    trigger = bool(
        latest["brent_ret5"] > 0
        and latest["fx_ret5"] > 0
        and latest["brent_z5"] > 0
        and latest["fx_z5"] > 0
        and latest["interaction"] > 0
    )
    if not synchronized:
        state = "NO_SIGNAL_FEATURES_NOT_SYNCHRONIZED"
    elif verdict != "SURVIVED":
        state = "NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED"
    elif not trigger:
        state = "NO_CURRENT_TRIGGER"
    else:
        state = "PROXY_TRIGGER_PRESENT_NEXT_IMOEX_CLOSE_PENDING"
    return {
        "as_of_date": pd.Timestamp(latest["date"]).date().isoformat(),
        "latest_source_dates": latest_dates,
        "synchronized_latest_observation": synchronized,
        "brent_5obs_log_return": float(latest["brent_ret5"]),
        "cnyrub_5obs_log_return": float(latest["fx_ret5"]),
        "brent_z5": float(latest["brent_z5"]),
        "cnyrub_z5": float(latest["fx_z5"]),
        "positive_quadrant_trigger": trigger,
        "interaction_feature": float(latest["interaction"]),
        "hypothesis_status": verdict,
        "state": state,
        "execution_status": "BLOCKED_PROXY_ONLY_NO_VERIFIED_FORTS_CONTRACT_PRICE_SPREAD_LIQUIDITY_OR_MARGIN",
        "invalidation": "Either 5-observation return or causal z-score is non-positive; features are stale/unsynchronized; or hypothesis is not SURVIVED. No chasing.",
    }


def main() -> int:
    result = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "hypothesis": "H-FP-007 Oil-FX Transmission",
        "status": "BLOCKED",
    }
    try:
        series, source_meta = load_series()
        panel = build_panel(series)
        result["data_sources"] = source_meta
        result["coverage"] = {
            "synchronized_rows": int(len(panel)),
            "first_date": panel["date"].min().date().isoformat(),
            "last_date": panel["date"].max().date().isoformat(),
            "feature_valid_rows": int(panel[["brent_z5", "fx_z5", "imoex_z5", "interaction"]].notna().all(axis=1).sum()),
            "boundary": "BRENT_FUT_YAHOO is a vendor continuous-futures proxy; CNYRUB_TOM and IMOEX are underlying/index proxies; no actual FORTS PnL.",
        }
        test = evaluate(panel, series["IMOEX"])
        signal = current_signal(panel, test["status"], series)
        result.update({
            "status": test["status"],
            "test": test,
            "current_signal": signal,
            "decision": (
                "Proxy hypothesis passed all frozen gates; this is not an executable FORTS signal."
                if test["status"] == "SURVIVED"
                else f"H-FP-007 {test['status']}; no signal or trade."
            ),
        })
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["decision"] = "TEST/SIGNAL blocked by missing input or failed invariant. No proxy substitution."

    lines = [
        "# H-FP-007 — Oil-FX Transmission",
        "",
        f"- Generated UTC: {result['generated_at_utc']}",
        f"- Verdict: **{result['status']}**",
        "",
        "## Decision",
        result.get("decision", ""),
        "",
        "## Frozen design",
        "- Inputs: BRENT_FUT_YAHOO (Yahoo BZ=F), CNYRUB_TOM (MOEX), IMOEX (MOEX), raw global_macro.sqlite, daily candles.",
        "- Feature: trailing 5-observation log returns; each series standardized against the prior 252 observations (minimum 126), excluding current observation.",
        "- Interaction: max(z_Brent, 0) × max(z_CNYRUB, 0), only when both raw 5-observation returns are positive. CNY/RUB up means RUB weaker.",
        "- Full model: intercept + z_Brent + z_CNYRUB + z_IMOEX + positive-quadrant interaction. Reduced model omits only the interaction.",
        "- Target: next H1–H5 usable IMOEX closes after signal-date close. Entry for event portfolio: next IMOEX close after signal.",
        "- Chronological split: first 70% train, final 30% OOS; purge H observations from training for each horizon.",
        "- Event rule: both raw returns and both causal z-scores positive; five-session cooldown; LONG only.",
        "- Primary round-trip cost 20 bps; sensitivities 10/20/30/50 bps.",
        "- Inference: 10,000 circular moving-block bootstrap replications, block length 5; Holm FWER 5% over 15 comparisons.",
        "- Survival requires at every H1–H5: positive training interaction coefficient; positive OOS forecast-loss improvement with positive one-sided 95% lower bound and Holm p≤0.05; positive net event return and lower bound with Holm p≤0.05; positive net excess over cost-matched unconditional LONG with lower bound and Holm p≤0.05.",
        "",
    ]
    for key in ("data_sources", "coverage"):
        if result.get(key):
            lines += [f"## {key}", ""]
            for k, v in result[key].items():
                lines.append(f"- {k}: {v}")
            lines.append("")
    if result.get("test", {}).get("horizons"):
        lines += [
            "## OOS results",
            "",
            "| H | Train N | OOS N | Events | Interaction beta | OOS loss improvement | L95 | Holm p | Net mean | Net L95 | Net Holm | Net excess | Excess L95 | Excess Holm |",
            "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for h, d in result["test"]["horizons"].items():
            def fmt(v):
                return "NA" if v is None else f"{v:.6f}"
            lines.append("| " + " | ".join([
                h, str(d.get("train_n", "NA")), str(d.get("oos_n", "NA")),
                str(d.get("event_n", result["test"].get("events", 0))),
                fmt(d.get("interaction_beta_train")),
                fmt(d.get("oos_loss_improvement_mean")),
                fmt(d.get("oos_loss_improvement_lower_95")),
                fmt(d.get("forecast_improvement_holm_p")),
                fmt(d.get("net_mean")), fmt(d.get("net_lower_95")),
                fmt(d.get("net_holm_p")), fmt(d.get("net_excess_mean")),
                fmt(d.get("net_excess_lower_95")), fmt(d.get("excess_holm_p")),
            ]) + " |")
        lines += ["", "### Cost sensitivity", ""]
        for h, d in result["test"]["horizons"].items():
            sens = d.get("cost_sensitivity_net_mean", {})
            lines.append(f"- {h}: " + ", ".join(f"{c} bps={v:.6f}" for c, v in sens.items() if v is not None))
        lines += ["", "### OOS event rows", "",
                  "| Signal | Entry | Brent 5obs | CNY/RUB 5obs | Brent z | FX z | H1 | H2 | H3 | H4 | H5 |",
                  "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for r in result["test"]["oos_event_rows"]:
            lines.append(
                f"| {r['signal_date']} | {r['entry_date']} | {r['brent_ret5']:.5f} | {r['fx_ret5']:.5f} | "
                f"{r['brent_z5']:.3f} | {r['fx_z5']:.3f} | " +
                " | ".join(f"{r[f'H{h}']:.5f}" for h in HORIZONS) + " |"
            )
    elif result.get("error"):
        lines += ["## Blocked", "", result["error"], ""]
    lines += [
        "## Current signal",
        "",
    ]
    if result.get("current_signal"):
        for k, v in result["current_signal"].items():
            lines.append(f"- {k}: {v}")
    else:
        lines.append("- Unavailable.")
    lines += [
        "",
        "## Limitations",
        "- BRENT_FUT_YAHOO is Yahoo BZ=F continuous-futures proxy; its roll stitching and contract mapping are not audited.",
        "- CNYRUB_TOM is a MOEX FX underlying proxy; it is not the FORTS CNY/RUB futures contract.",
        "- IMOEX is an index proxy, not MIX futures PnL.",
        "- No actual FORTS historical prices, contract multipliers, roll rules, quotes, spread, liquidity or margin are tested.",
        "- Daily close timestamps are normalized to UTC dates; exchange-session timestamp semantics are not reconstructed.",
        "- Historical revisions/source corrections may affect results; this is not point-in-time vintage data.",
        "- Proxy survival cannot authorize a trade. Actual contract validation and Portfolio Agent compatibility remain mandatory.",
        "- No post-result parameter changes or rescue variants are permitted.",
        "",
        "## Reproducibility",
        "",
        f"- Runner: {Path(__file__).resolve().relative_to(ROOT)}",
        f"- Human report: {REPORT.relative_to(ROOT)}",
        f"- Machine output (local/gitignored): {MACHINE.relative_to(ROOT)}",
        "- No network access, API keys, source database mutation or additional user uploads.",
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
        s = result["current_signal"]
        print(f"Signal: {s.get('state')} | as_of={s.get('as_of_date')}")
        print(f"Execution: {s.get('execution_status')}")
    return 1 if result["status"] == "BLOCKED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
