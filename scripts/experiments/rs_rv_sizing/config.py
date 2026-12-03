from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB = ROOT / "data/processed/moex_daily_adjusted.sqlite"
DEFAULT_MEMBERSHIP = ROOT / "data/processed/top50/top50_membership.parquet"
DEFAULT_OUTPUT = ROOT / "data/interim/rs_rv_sizing"
DEFAULT_REPORT = ROOT / "docs/research/models/results/rs_rv_sizing"

FORMATION_WINDOW = 240
RV_WINDOW = 60
REBALANCE_INTERVAL = 60
TOP_N = 10
TRADING_DAYS_PER_YEAR = 252
RV_WEIGHTS = {1: 0.10, 2: 0.075, 3: 0.05, 4: 0.025, 5: 0.0}
MISSING_RV_WEIGHT = 0.10
RANDOM_PERMUTATIONS = 250
RANDOM_SEED = 20261204
BOOTSTRAP_REPS = 2000
BOOTSTRAP_BLOCKS = (60, 120)
HAC_LAG = 59
DELISTING_GRACE_SESSIONS = 60
BOARDS = ("TQBR", "EQBR")
EXCLUDED_TICKERS = ("GAZC", "GAZS", "GAZT")
SUSPENSION_START = "2022-02-28"
SUSPENSION_END = "2022-03-23"
