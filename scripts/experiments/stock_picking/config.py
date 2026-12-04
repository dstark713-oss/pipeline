from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PANEL_PATH = ROOT / "data/processed/top50/top50_panel.parquet"
ADJUSTED_DB_PATH = ROOT / "data/processed/moex_daily_adjusted.sqlite"
OUTPUT_DIR = ROOT / "data/interim/stock_picking/targets"
FEATURE_OUTPUT_DIR = ROOT / "data/interim/stock_picking/features"
HORIZONS = (5, 20, 60)
BOARDS = ("TQBR", "EQBR")
BOARD_PRIORITY = {"TQBR": 0, "EQBR": 1}
SUSPENSION_START = "2022-02-28"
SUSPENSION_END = "2022-03-23"
