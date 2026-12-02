"""Frozen configuration for DM-002 Part 1."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_DB = ROOT / "data/processed/moex_daily_adjusted.sqlite"
DEFAULT_MEMBERSHIP = ROOT / "data/processed/top50/top50_membership.parquet"
DEFAULT_OUTPUT = ROOT / "data/interim/dm002_part1"
DEFAULT_REPORTS = ROOT / "docs/research/hypothesis_research/results/dm002"
TABLE = "adjusted_daily_bars"
BOARDS = ("TQBR", "EQBR")
BOARD_PRIORITY = {"TQBR": 0, "EQBR": 1}
EXCLUDED_TICKERS = ("GAZC", "GAZS", "GAZT")
SUSPENSION_START = "2022-02-28"
SUSPENSION_END = "2022-03-23"
SOURCE_START = "2004-01-01"
ACTIVITY_WINDOW = 60
ACTIVITY_MIN_OBSERVATIONS = 40
ACTIVITY_MAD_SCALE = 1.4826
LIQUIDITY_WINDOW = 60
LIQUIDITY_MIN_OBSERVATIONS = 40
RV_WINDOW = 60
PAST_RETURN_WINDOWS = (20, 60, 120, 240)
FUTURE_HORIZONS = (5, 20, 60)
MIN_IC_COHORT = 10
MIN_QUINTILE_COHORT = 15
MIN_REGRESSION_COHORT = 20
MIN_HAC_VALID_DATES = 30
PERIODS = (
    ("2005_2012", "2005-01-01", "2012-12-31"),
    ("2013_2019", "2013-01-01", "2019-12-31"),
    ("2020_2026", "2020-01-01", "2026-12-31"),
)
