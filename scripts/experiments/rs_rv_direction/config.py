from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB = ROOT / "data/processed/moex_daily_adjusted.sqlite"
DEFAULT_MEMBERSHIP = ROOT / "data/processed/top50/top50_membership.parquet"
DEFAULT_OUTPUT = ROOT / "data/interim/rs_rv_direction"
DEFAULT_REPORT = ROOT / "docs/research/models/results/rs_rv_direction"

RS_WINDOW = 240
RV_WINDOW = 60
REBALANCE_INTERVAL = 60
TOP_N = 10
TRADING_DAYS = 252
BOOTSTRAP_REPS = 1000
SEED = 20261204
MIN_TRAIN_SESSIONS = 756
PURGE_SESSIONS = 60
UP_THRESHOLD = 0.55
DOWN_THRESHOLD = 0.45
WEIGHTS = {1: 0.10, 2: 0.075, 3: 0.05, 4: 0.025, 5: 0.0}
BOARDS = ("TQBR", "EQBR")
EXCLUDED_TICKERS = ("GAZC", "GAZS", "GAZT")
SUSPENSION_START = "2022-02-28"
SUSPENSION_END = "2022-03-23"
DELISTING_GRACE_SESSIONS = 60
