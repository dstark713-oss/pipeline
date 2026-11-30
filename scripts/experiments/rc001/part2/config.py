"""Predeclared configuration for the RC-001 portfolio-application experiment."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_PANEL = ROOT / "data/processed/top50/top50_panel.parquet"
DEFAULT_OUTPUT = ROOT / "data/interim/rc001_part2"
DEFAULT_REPORTS = ROOT / "docs/research/hypothesis_research/results/rc001"

FORMATION_WINDOW = 60
HOLDING_HORIZONS = (5, 20, 60)
EXCLUDED_TOP_FRACTIONS = (0.20, 0.40, 0.60, 0.80)
MIN_CROSS_SECTION = 10
TRADING_DAYS_PER_YEAR = 252
INITIAL_CAPITAL = 1.0

# Part 2 is a gross, zero-cash-yield diagnostic. Costs and cash remuneration
# are deliberately excluded and must not be inferred from these results.
CASH_DAILY_RETURN = 0.0
TRANSACTION_COST_BPS = 0.0
