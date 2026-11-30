from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from common import (
    HORIZONS, WINDOWS, assign_quintiles, future_rolling_count,
    future_rolling_sum, load_inputs, period_name,
)


def build_security_date_panel(
    db_path: Path, membership_path: Path, machine_dir: Path
) -> tuple[pd.DataFrame, dict]:
    membership, close, present, calendar, source_meta = load_inputs(
        db_path, membership_path
    )
    valid_close = close.notna()
    returns = np.log(close / close.shift(1))
    adjacent_valid = valid_close & valid_close.shift(1, fill_value=False)
    returns = returns.where(adjacent_valid)

    # Counts of missing future sessions distinguish absent source rows from invalid closes.
    absent_rows = (~present).astype("int8")
    invalid_close = (present & ~valid_close).astype("int8")
    cohorts = {d: g.copy() for d, g in membership.groupby("tradedate", sort=True)}
    member_sets = {
        d: set(g["secid"].astype(str)) for d, g in cohorts.items()
    }
    date_positions = {d: i for i, d in enumerate(calendar)}
    rows: list[dict] = []

    for window in WINDOWS:
        past = returns.rolling(window, min_periods=window).sum()
        for horizon in HORIZONS:
            future = future_rolling_sum(returns, horizon)
            missing_absent = future_rolling_count(absent_rows, horizon)
            missing_invalid = future_rolling_count(invalid_close, horizon)
            post_horizon_valid_20 = future_rolling_count(
                valid_close.astype("int8").shift(-horizon), 20
            )
            post_horizon_source_20 = future_rolling_count(
                present.astype("int8").shift(-horizon), 20
            )

            for date, cohort in cohorts.items():
                if date not in past.index:
                    continue
                names = cohort["secid"].astype(str).tolist()
                signal = past.loc[date, names].replace([np.inf, -np.inf], np.nan)
                signal = signal.dropna()
                if signal.empty:
                    continue
                names = signal.index.to_numpy(dtype=str)
                scores = signal.to_numpy(dtype=np.float64)
                future_values = future.loc[date, names].to_numpy(dtype=np.float64)
                observed = np.isfinite(future_values)
                median_future = (
                    float(np.median(future_values[observed])) if observed.any() else np.nan
                )
                relative_future = future_values - median_future
                quintiles = assign_quintiles(scores, names)
                signal_order = np.lexsort((names, scores))
                signal_rank = np.empty(len(names), dtype=np.int32)
                signal_rank[signal_order] = np.arange(1, len(names) + 1)

                cohort_indexed = cohort.set_index("secid").reindex(names)
                values = pd.to_numeric(
                    cohort_indexed["value_60d"], errors="coerce"
                ).to_numpy(dtype=np.float64)
                value_order = np.lexsort((names, -np.nan_to_num(values, nan=-np.inf)))
                pit_rank = np.empty(len(names), dtype=np.int32)
                pit_rank[value_order] = np.arange(1, len(names) + 1)

                pos = date_positions[date]
                end_pos = pos + horizon
                end_date = calendar[end_pos] if end_pos < len(calendar) else pd.NaT
                end_members = member_sets.get(end_date, set()) if pd.notna(end_date) else set()
                membership_status_known = pd.notna(end_date) and end_date in member_sets
                absent_count = missing_absent.loc[date, names].to_numpy(dtype=float)
                invalid_count = missing_invalid.loc[date, names].to_numpy(dtype=float)
                post_valid_count = post_horizon_valid_20.loc[date, names].to_numpy(dtype=float)
                post_source_count = post_horizon_source_20.loc[date, names].to_numpy(dtype=float)

                for i, secid in enumerate(names):
                    is_observed = bool(observed[i])
                    at_end = bool(secid in end_members) if membership_status_known else np.nan
                    rows.append({
                        "tradedate": date,
                        "formation_window": window,
                        "future_horizon": horizon,
                        "secid": secid,
                        "signal": float(scores[i]),
                        "signal_rank": int(signal_rank[i]),
                        "signal_rank_pct": float(signal_rank[i] / len(names)),
                        "signal_decile": min(10, int((signal_rank[i] - 1) * 10 / len(names)) + 1),
                        "signal_quintile": int(quintiles[i]),
                        "pit_value_60d": float(values[i]) if np.isfinite(values[i]) else np.nan,
                        "pit_value_rank": int(pit_rank[i]),
                        "pit_rank_band": (
                            "top_10" if pit_rank[i] <= 10 else
                            "11_25" if pit_rank[i] <= 25 else "26_50"
                        ),
                        "future_return": float(future_values[i]) if is_observed else np.nan,
                        "future_relative_return": float(relative_future[i]) if is_observed else np.nan,
                        "future_observed": is_observed,
                        "future_coverage": float(observed.mean()),
                        "missing_source_rows": int(absent_count[i]) if np.isfinite(absent_count[i]) else np.nan,
                        "present_invalid_close_rows": int(invalid_count[i]) if np.isfinite(invalid_count[i]) else np.nan,
                        "post_horizon_valid_closes_next_20": int(post_valid_count[i]) if np.isfinite(post_valid_count[i]) else np.nan,
                        "post_horizon_source_rows_next_20": int(post_source_count[i]) if np.isfinite(post_source_count[i]) else np.nan,
                        "missing_outcome_no_valid_close_next_20": (
                            bool(post_valid_count[i] == 0)
                            if (not is_observed and np.isfinite(post_valid_count[i])) else np.nan
                        ),
                        "member_at_horizon_end": at_end if pd.notna(end_date) else np.nan,
                        "period": period_name(date),
                    })

    panel = pd.DataFrame(rows)
    if panel.empty:
        raise RuntimeError("F1 generated no signal-valid instrument/date observations.")
    machine_dir.mkdir(parents=True, exist_ok=True)
    panel.to_parquet(machine_dir / "f1_instrument_date_panel.parquet", index=False)

    # Aggregates retain denominators; missing outcomes are never imputed.
    by_quintile = (
        panel.groupby(
            ["formation_window", "future_horizon", "period", "signal_quintile"],
            as_index=False,
        )
        .agg(
            signal_observations=("secid", "size"),
            observed_outcomes=("future_observed", "sum"),
            coverage=("future_observed", "mean"),
            mean_missing_source_rows=("missing_source_rows", "mean"),
            mean_invalid_close_rows=("present_invalid_close_rows", "mean"),
            share_missing_with_no_valid_close_next_20=("missing_outcome_no_valid_close_next_20", "mean"),
            share_not_member_at_horizon_end=("member_at_horizon_end", lambda x: float(x.eq(False).mean()) if x.notna().any() else np.nan),
        )
    )
    by_decile = (
        panel.groupby(
            ["formation_window", "future_horizon", "period", "signal_decile"],
            as_index=False,
        )
        .agg(
            signal_observations=("secid", "size"),
            observed_outcomes=("future_observed", "sum"),
            coverage=("future_observed", "mean"),
        )
    )
    missingness = (
        panel.groupby(
            ["formation_window", "future_horizon", "period", "signal_quintile",
             "member_at_horizon_end", "future_observed"],
            dropna=False, as_index=False,
        )
        .size()
    )
    for name, frame in (
        ("f1_coverage_by_signal_quintile.csv", by_quintile),
        ("f1_coverage_by_signal_decile.csv", by_decile),
        ("f1_missingness_membership_cross_tab.csv", missingness),
    ):
        frame.to_csv(machine_dir / name, index=False)

    metadata = {
        **source_meta,
        "purpose": "Describe future-outcome attrition conditional on signal rank and PIT cohort.",
        "panel_rows": int(len(panel)),
        "missing_outcomes": int((~panel["future_observed"]).sum()),
        "missingness_policy": "No imputation; future outcomes require all H adjacent future returns.",
        "membership_exit_interpretation": "Membership at horizon end is a descriptive state, not assumed to cause missing prices.",
    }
    return panel, metadata
