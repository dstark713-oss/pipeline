from __future__ import annotations

import numpy as np
import pandas as pd

from .config import MISSING_RV_WEIGHT, RANDOM_PERMUTATIONS, RV_WEIGHTS, TRADING_DAYS_PER_YEAR


def target_weights(signal: pd.DataFrame, mode: str, rng: np.random.Generator | None = None) -> pd.Series:
    names = signal["secid"].astype(str).tolist()
    if len(names) != 10 or len(set(names)) != 10:
        raise ValueError("Every rebalance signal must contain exactly ten unique RS names.")
    if mode == "equal":
        values = np.full(10, 0.10, dtype=float)
    else:
        values = np.array([
            RV_WEIGHTS.get(int(q), MISSING_RV_WEIGHT) if pd.notna(q) else MISSING_RV_WEIGHT
            for q in signal["rv_quintile"]
        ], dtype=float)
        if mode == "random":
            if rng is None:
                raise ValueError("Random assignment requires an RNG.")
            values = rng.permutation(values)
        elif mode != "rv":
            raise ValueError(f"Unknown portfolio mode: {mode}")
    if np.any(values < 0) or values.sum() > 1.0 + 1e-10:
        raise ValueError("Target weights violate long-only or capital constraints.")
    return pd.Series(values, index=names, dtype=float)


def _turnover_array(previous_weights: np.ndarray, previous_cash: float, target_weights: np.ndarray) -> float:
    target_cash = 1.0 - float(target_weights.sum())
    return float((np.abs(target_weights - previous_weights).sum() + abs(target_cash - previous_cash)) / 2.0)


def simulate_portfolio(
    returns: pd.DataFrame,
    stale: pd.DataFrame,
    terminal: pd.DataFrame,
    signals: pd.DataFrame,
    rebalance_dates: list[pd.Timestamp],
    mode: str,
    seed: int = 0,
) -> tuple[pd.DataFrame, dict]:
    """Simulate with NumPy arrays; quantities remain fixed between rebalances."""
    signal_by_date = {
        date: group.sort_values("rs_rank")
        for date, group in signals.groupby("date", sort=True)
    }
    schedule = set(rebalance_dates)
    first_date = rebalance_dates[0]
    first_position = returns.index.get_loc(first_date)
    rng = np.random.default_rng(seed)

    columns = returns.columns.astype(str)
    column_positions = {ticker: position for position, ticker in enumerate(columns)}
    return_values = returns.to_numpy(dtype=float, copy=False)
    stale_values = stale.to_numpy(dtype=bool, copy=False)
    terminal_values = terminal.to_numpy(dtype=bool, copy=False)

    initial_signal = signal_by_date.get(first_date)
    if initial_signal is None:
        raise ValueError("First scheduled rebalance date has no valid RS TOP10 signal.")

    holdings = np.zeros(len(columns), dtype=float)
    initial_target = target_weights(initial_signal, mode, rng if mode == "random" else None)
    for ticker, weight in initial_target.items():
        holdings[column_positions[ticker]] = float(weight)

    cash = 1.0 - float(initial_target.sum())
    nav = 1.0
    turnover_values = [1.0 - cash]
    records: list[dict] = []
    missing_rebalance_dates = 0

    for position in range(first_position + 1, len(returns.index)):
        date = returns.index[position]
        previous_nav = nav
        if previous_nav > 0:
            exposure = holdings / previous_nav
            cash_weight = cash / previous_nav
        else:
            exposure = np.zeros_like(holdings)
            cash_weight = 0.0

        held_positions = np.flatnonzero(holdings > 0)
        day_returns = return_values[position, held_positions]
        complete = bool(np.isfinite(day_returns).all())

        stale_weight = float(exposure[held_positions][stale_values[position, held_positions]].sum())
        terminal_weight = float(exposure[held_positions][terminal_values[position, held_positions]].sum())

        if complete and previous_nav > 0:
            holdings[held_positions] *= 1.0 + day_returns
            nav = float(holdings.sum() + cash)
            portfolio_return = nav / previous_nav - 1.0
        else:
            portfolio_return = np.nan

        records.append({
            "date": date,
            "portfolio_return": portfolio_return,
            "valid": complete,
            "invested_weight": float(exposure.sum()),
            "cash_weight": float(cash_weight),
            "stale_weight": stale_weight,
            "terminal_weight": terminal_weight,
            "ending_nav": nav,
        })

        # Rebalance after today's close; the new target earns returns from tomorrow.
        if date in schedule:
            signal = signal_by_date.get(date)
            if signal is None:
                missing_rebalance_dates += 1
                continue

            current_nav = nav
            target = target_weights(signal, mode, rng if mode == "random" else None)
            target_array = np.zeros(len(columns), dtype=float)
            for ticker, weight in target.items():
                target_array[column_positions[ticker]] = float(weight)

            previous_weights = holdings / current_nav if current_nav > 0 else np.zeros_like(holdings)
            previous_cash = cash / current_nav if current_nav > 0 else 0.0
            turnover_values.append(_turnover_array(previous_weights, previous_cash, target_array))

            holdings = target_array * current_nav
            cash = (1.0 - float(target_array.sum())) * current_nav

    daily = pd.DataFrame.from_records(records)
    turnover = {
        "rebalance_count": len(turnover_values),
        "mean_one_way_turnover": float(np.mean(turnover_values)) if turnover_values else np.nan,
        "total_one_way_turnover": float(np.sum(turnover_values)) if turnover_values else 0.0,
        "missed_signal_rebalances": missing_rebalance_dates,
    }
    return daily, turnover


def calculate_metrics(daily: pd.DataFrame) -> dict:
    if daily.empty:
        return {}
    valid = daily.loc[daily["valid"]].copy()
    returns = valid["portfolio_return"].astype(float)
    coverage = len(valid) / len(daily)
    result = {
        "valid_days": int(len(valid)),
        "calendar_days": int(len(daily)),
        "valid_day_coverage": float(coverage),
        "path_complete": bool(len(valid) == len(daily)),
    }
    if not len(valid) or len(valid) != len(daily):
        return result
    wealth = (1.0 + returns).cumprod()
    years = len(returns) / TRADING_DAYS_PER_YEAR
    ending = float(wealth.iloc[-1])
    cagr = ending ** (1.0 / years) - 1.0 if years > 0 and ending > 0 else (-1.0 if ending <= 0 else np.nan)
    daily_std = float(returns.std(ddof=1))
    annual_vol = daily_std * np.sqrt(TRADING_DAYS_PER_YEAR)
    drawdown = wealth / wealth.cummax() - 1.0
    max_drawdown = float(drawdown.min())
    sharpe = float(returns.mean() / daily_std * np.sqrt(TRADING_DAYS_PER_YEAR)) if daily_std > 0 else np.nan
    result.update({
        "ending_wealth": ending,
        "cagr": float(cagr),
        "annualized_volatility": float(annual_vol),
        "max_drawdown": max_drawdown,
        "sharpe_zero_rf": sharpe,
        "calmar": float(cagr / abs(max_drawdown)) if max_drawdown < 0 else np.nan,
        "mean_invested_weight": float(daily["invested_weight"].mean()),
        "mean_cash_weight": float(daily["cash_weight"].mean()),
        "mean_stale_weight": float(daily["stale_weight"].mean()),
        "max_stale_weight": float(daily["stale_weight"].max()),
        "stale_exposure_days": int((daily["stale_weight"] > 0).sum()),
        "mean_terminal_weight": float(daily["terminal_weight"].mean()),
        "terminal_exposure_days": int((daily["terminal_weight"] > 0).sum()),
    })
    return result


def run_random_control(
    returns: pd.DataFrame,
    stale: pd.DataFrame,
    terminal: pd.DataFrame,
    signals: pd.DataFrame,
    rebalance_dates: list[pd.Timestamp],
    permutations: int = RANDOM_PERMUTATIONS,
    seed: int = 0,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    metric_rows = []
    daily_paths = []
    for draw in range(permutations):
        daily, turnover = simulate_portfolio(
            returns, stale, terminal, signals, rebalance_dates,
            mode="random", seed=seed + draw,
        )
        metrics = calculate_metrics(daily)
        metric_rows.append({"permutation": draw, **metrics, **turnover})
        daily_paths.append(daily["portfolio_return"].to_numpy(float))
        if (draw + 1) % 25 == 0 or draw + 1 == permutations:
            print(f"Random control: {draw + 1}/{permutations} permutations", flush=True)
    return pd.DataFrame(metric_rows), pd.DataFrame(daily_paths).T
