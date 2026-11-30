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

    absent_rows = (~present).astype("int8")
    invalid_close = (present & ~valid_close).astype("int8")
    date_codes = calendar.get_indexer(membership["tradedate"])
    ticker_codes = close.columns.get_indexer(membership["secid"])
    if (date_codes < 0).any() or (ticker_codes < 0).any():
        raise RuntimeError("Could not map PIT membership rows to the source panel.")

    membership_index = pd.MultiIndex.from_frame(
        membership[["tradedate", "secid"]]
    )
    membership_snapshot_dates = pd.DatetimeIndex(
        membership["tradedate"].unique()
    ).to_numpy()

    # PIT VALUE ranks are assigned on the full membership cohort, before
    # filtering rows with unavailable historical signal returns.
    pit_value_rank = np.empty(len(membership), dtype=np.int32)
    membership_secids = membership["secid"].to_numpy(dtype=str)
    membership_values = membership["value_60d"].to_numpy(dtype=float)
    for indices in membership.groupby("tradedate", sort=False).indices.values():
        indices = np.asarray(indices, dtype=np.int64)
        order = np.lexsort((
            membership_secids[indices],
            -np.nan_to_num(membership_values[indices], nan=-np.inf),
        ))
        pit_value_rank[indices[order]] = np.arange(1, len(indices) + 1)
    membership["pit_value_rank"] = pit_value_rank

    frames = []

    for window in WINDOWS:
        past = returns.rolling(window, min_periods=window).sum().to_numpy()
        for horizon in HORIZONS:
            future = future_rolling_sum(returns, horizon).to_numpy()
            missing_absent = future_rolling_count(absent_rows, horizon).to_numpy()
            missing_invalid = future_rolling_count(invalid_close, horizon).to_numpy()
            post_valid = future_rolling_count(
                valid_close.astype("int8").shift(-horizon), 20
            ).to_numpy()
            post_source = future_rolling_count(
                present.astype("int8").shift(-horizon), 20
            ).to_numpy()

            signal_all = past[date_codes, ticker_codes]
            signal_valid = np.isfinite(signal_all)
            if not signal_valid.any():
                continue

            frame = membership.loc[signal_valid].copy().reset_index(drop=True)
            row_dates = date_codes[signal_valid]
            col_names = ticker_codes[signal_valid]
            scores = signal_all[signal_valid]
            future_values = future[row_dates, col_names]
            observed = np.isfinite(future_values)
            absent_count = missing_absent[row_dates, col_names]
            invalid_count = missing_invalid[row_dates, col_names]
            post_valid_count = post_valid[row_dates, col_names]
            post_source_count = post_source[row_dates, col_names]

            frame["signal"] = scores
            frame["future_return"] = future_values
            frame["future_observed"] = observed
            frame["missing_source_rows"] = absent_count
            frame["present_invalid_close_rows"] = invalid_count
            frame["post_horizon_valid_closes_next_20"] = post_valid_count
            frame["post_horizon_source_rows_next_20"] = post_source_count
            frame["future_relative_return"] = (
                frame["future_return"]
                - frame.groupby("tradedate")["future_return"].transform("median")
            )
            frame["future_coverage"] = frame.groupby("tradedate")[
                "future_observed"
            ].transform("mean")

            signal_rank = np.empty(len(frame), dtype=np.int32)
            signal_quintile = np.empty(len(frame), dtype=np.int8)
            pit_rank = np.empty(len(frame), dtype=np.int32)
            secids = frame["secid"].to_numpy(dtype=str)
            pit_rank = frame["pit_value_rank"].to_numpy(dtype=np.int32)

            for indices in frame.groupby("tradedate", sort=False).indices.values():
                indices = np.asarray(indices, dtype=np.int64)
                n = len(indices)
                signal_order = np.lexsort((secids[indices], scores[indices]))
                signal_rank[indices[signal_order]] = np.arange(1, n + 1)
                signal_quintile[indices] = assign_quintiles(
                    scores[indices], secids[indices]
                )
            frame["signal_rank"] = signal_rank
            frame["signal_rank_pct"] = signal_rank / frame.groupby("tradedate")["secid"].transform("size").to_numpy()
            frame["signal_decile"] = np.minimum(
                10,
                ((signal_rank - 1) * 10
                 / frame.groupby("tradedate")["secid"].transform("size").to_numpy()).astype(int) + 1,
            )
            frame["signal_quintile"] = signal_quintile
            frame["pit_rank_band"] = np.select([
                [pit_rank <= 10, pit_rank <= 25],
                ["top_10", "11_25"],
                default="26_50",
            )

            end_positions = row_dates + horizon
            end_known = end_positions < len(calendar)
            end_dates = np.full(len(frame), np.datetime64("NaT"), dtype="datetime64[ns]")
            end_dates[end_known] = calendar.to_numpy()[end_positions[end_known]]
            end_index = pd.MultiIndex.from_arrays([
                pd.to_datetime(end_dates), frame["secid"].to_numpy(dtype=str)
            ])
            at_end = end_index.isin(membership_index)
            membership_state = np.empty(len(frame), dtype=object)
            membership_state[:] = np.nan
            snapshot_known = end_known & np.isin(end_dates, membership_snapshot_dates)
            membership_state[snapshot_known] = at_end[snapshot_known]
            frame["member_at_horizon_end"] = membership_state

            years = frame["tradedate"].dt.year.to_numpy()
            frame["period"] = np.select(
                [(years >= 2005) & (years <= 2012),
                 (years >= 2013) & (years <= 2019),
                 (years >= 2020) & (years <= 2026)],
                ["2005_2012", "2013_2019", "2020_2026"],
                default="outside_defined_periods",
            )
            frame["missing_outcome_no_valid_close_next_20"] = np.where(
                (~observed) & np.isfinite(post_valid_count),
                post_valid_count == 0,
                np.nan,
            )
            frame["formation_window"] = window
            frame["future_horizon"] = horizon
            frames.append(frame)

    if not frames:
        raise RuntimeError("F1 generated no signal-valid instrument/date observations.")
    panel = pd.concat(frames, ignore_index=True)
    machine_dir.mkdir(parents=True, exist_ok=True)
    panel.to_parquet(machine_dir / "f1_instrument_date_panel.parquet", index=False)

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
            share_missing_with_no_valid_close_next_20=(
                "missing_outcome_no_valid_close_next_20", "mean"
            ),
            share_not_member_at_horizon_end=(
                "member_at_horizon_end",
                lambda x: float(x.eq(False).mean()) if x.notna().any() else np.nan,
            ),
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
    by_quintile.to_csv(machine_dir / "f1_coverage_by_signal_quintile.csv", index=False)
    by_decile.to_csv(machine_dir / "f1_coverage_by_signal_decile.csv", index=False)
    missingness.to_csv(machine_dir / "f1_missingness_membership_cross_tab.csv", index=False)

    metadata = {
        **source_meta,
        "purpose": "Describe future-outcome attrition conditional on signal rank and PIT cohort.",
        "panel_rows": int(len(panel)),
        "missing_outcomes": int((~panel["future_observed"]).sum()),
        "missingness_policy": "No imputation; future outcomes require all H adjacent future returns.",
        "price_resumption": "For missing outcomes, count valid Close observations in the 20 source-calendar sessions after the target horizon.",
        "membership_exit_interpretation": "Membership at horizon end is a descriptive state, not assumed to cause missing prices.",
    }
    return panel, metadata
