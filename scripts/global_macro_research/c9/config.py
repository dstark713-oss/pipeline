from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PROCESSED_DB = ROOT / "data" / "gm_dataset" / "global_macro_processed.sqlite"
DEFAULT_DECISION_DB = ROOT / "data" / "gm_dataset" / "global_macro_decision_panel.sqlite"
DEFAULT_OUTPUT_DB = ROOT / "data" / "gm_dataset" / "c9" / "components" / "c9_components.sqlite"
DEFAULT_REPORT = (
    ROOT / "docs" / "research" / "global_macro_trading" / "reports" / "c9"
    / "component_construction_report.md"
)

TARGET_IDS = ("NASDAQ100_INDEX", "BTCUSDT_SPOT")
FACTOR_IDS = ("SP500_INDEX", "DXY", "US10Y", "US13W")
REQUIRED_IDS = TARGET_IDS + FACTOR_IDS
YIELD_IDS = frozenset({"US10Y", "US13W"})
PRICE_IDS = frozenset(set(REQUIRED_IDS) - set(YIELD_IDS))

MIN_OLS_HISTORY = 504
MAX_CONDITION_NUMBER = 10_000.0
ELIGIBLE_FEATURE_STATUSES = frozenset({
    "FRESH_PREVIOUS_CALENDAR_DAY",
    "STALE_ASOF",
})
ELIGIBLE_PIT_STATUS = "DATE_BASED_APPROXIMATION"
