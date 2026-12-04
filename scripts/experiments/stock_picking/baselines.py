# scripts/experiments/stock_picking/baselines.py
from __future__ import annotations

import hashlib
import json

import numpy as np
import pandas as pd


def _rng(seed, date, draw):
    token = f"{seed}|{pd.Timestamp(date).strftime('%Y-%m-%d')}|{draw}".encode()
    return np.random.default_rng(int.from_bytes(hashlib.sha256(token).digest()[:8], "big"))


def iter_baseline_batches(
    panel, features, targets, draws=250, seed=20261204, top_n=10, date_batch_size=100
):
    """Yield bounded-memory batches; reuse each date's random draws across horizons."""
    if draws < 1 or top_n < 1 or date_batch_size < 1:
        raise ValueError("draws, top_n and date_batch_size must be positive")

    p = panel[["tradedate", "secid"]].copy()
    p["tradedate"] = pd.to_datetime(p.tradedate)
    p["secid"] = p.secid.astype(str).str.upper()
    f = features[["formation_date", "secid", "reference_rs_240_60_rank"]].copy()
    f["formation_date"] = pd.to_datetime(f.formation_date)
    f["secid"] = f.secid.astype(str).str.upper()
    t = targets[
        ["formation_date", "horizon", "secid", "target_relative_return", "forward_log_return"]
    ].copy()
    t["formation_date"] = pd.to_datetime(t.formation_date)
    t["secid"] = t.secid.astype(str).str.upper()

    feature_by_date = {
        date: group.set_index("secid")
        for date, group in f.groupby("formation_date", sort=False)
    }
    target_by_date_horizon = {
        (date, int(horizon)): group.set_index("secid")
        for (date, horizon), group in t.groupby(["formation_date", "horizon"], sort=False)
    }
    date_groups = list(p.groupby("tradedate", sort=True))
    total_dates = len(date_groups)
    selector_rows, random_rows = [], []

    for date_number, (date, cohort_frame) in enumerate(date_groups, start=1):
        cohort = sorted(set(cohort_frame.secid))
        ff = feature_by_date.get(date)
        if ff is None:
            continue
        eligible = [
            secid for secid in cohort
            if secid in ff.index and pd.notna(ff.at[secid, "reference_rs_240_60_rank"])
        ]
        ranked = sorted(eligible, key=lambda secid: (-float(ff.at[secid, "reference_rs_240_60_rank"]), secid))
        rs_selected = ranked[:top_n]
        sample_size = min(top_n, len(eligible))

        # Deterministic selections generated once per date and reused for H=5/20/60.
        random_selections = []
        for draw in range(draws):
            selected = (
                _rng(seed, date, draw).choice(eligible, size=sample_size, replace=False).tolist()
                if sample_size else []
            )
            selected.sort()
            random_selections.append((draw, selected))

        for horizon in (5, 20, 60):
            target = target_by_date_horizon.get((date, horizon))
            if target is None:
                continue

            def summarize(names):
                valid = [
                    secid for secid in names
                    if secid in target.index and pd.notna(target.at[secid, "target_relative_return"])
                ]
                relative = [float(target.at[secid, "target_relative_return"]) for secid in valid]
                raw = [
                    float(target.at[secid, "forward_log_return"])
                    for secid in valid if pd.notna(target.at[secid, "forward_log_return"])
                ]
                return (
                    len(valid),
                    float(np.mean(relative)) if relative else np.nan,
                    float(np.mean(raw)) if raw else np.nan,
                )

            for name, selected in (
                ("frozen_rs_240_60_top10", rs_selected),
                ("equal_weight_pit_top50", cohort),
            ):
                n_valid, mean_relative, mean_raw = summarize(selected)
                selector_rows.append(dict(
                    formation_date=date, horizon=horizon, baseline=name,
                    candidate_count=len(eligible) if name == "frozen_rs_240_60_top10" else len(cohort),
                    selected_count=len(selected),
                    selected_secids=json.dumps(selected, separators=(",", ":")),
                    valid_outcome_count=n_valid,
                    mean_target_relative_return=mean_relative,
                    mean_forward_log_return=mean_raw,
                ))

            for draw, selected in random_selections:
                n_valid, mean_relative, mean_raw = summarize(selected)
                random_rows.append(dict(
                    formation_date=date, horizon=horizon, draw=draw, seed=seed,
                    baseline="matched_random_top10", candidate_count=len(eligible),
                    selected_count=len(selected),
                    selected_secids=json.dumps(selected, separators=(",", ":")),
                    valid_outcome_count=n_valid,
                    mean_target_relative_return=mean_relative,
                    mean_forward_log_return=mean_raw,
                ))

        if date_number % date_batch_size == 0 or date_number == total_dates:
            yield pd.DataFrame(selector_rows), pd.DataFrame(random_rows), date_number, total_dates
            selector_rows, random_rows = [], []


def build_baselines(panel, features, targets, draws=250, seed=20261204, top_n=10):
    """In-memory compatibility wrapper for tests and small experiments."""
    selector_frames, random_frames = [], []
    for selectors, randoms, _, _ in iter_baseline_batches(
        panel, features, targets, draws=draws, seed=seed, top_n=top_n
    ):
        selector_frames.append(selectors)
        random_frames.append(randoms)
    return (
        pd.concat(selector_frames, ignore_index=True) if selector_frames else pd.DataFrame(),
        pd.concat(random_frames, ignore_index=True) if random_frames else pd.DataFrame(),
    )
