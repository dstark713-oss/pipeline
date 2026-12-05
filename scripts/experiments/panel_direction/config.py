from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB = ROOT / "data/processed/moex_daily_adjusted.sqlite"
DEFAULT_MEMBERSHIP = ROOT / "data/processed/top50/top50_membership.parquet"
DEFAULT_OUTPUT = ROOT / "data/interim/panel_direction"
DEFAULT_REPORT = ROOT / "docs/research/models/results/panel_direction"
DEFAULT_VALIDATION_OUTPUT = DEFAULT_OUTPUT / "validation"
DEFAULT_INITIAL_TRAIN_FRACTION = 0.50
DEFAULT_TEST_FRACTION = 0.10
HORIZONS = (5, 20, 60)
MIN_TARGET_COVERAGE = 0.80
FEATURE_MIN_COVERAGE = 0.80
TRADING_DAYS = 252
SEED = 20261206
CORE_FEATURES = ("r_0_5", "r_5_20", "r_20_60", "r_60_120", "s_xs", "v60", "v20_60")
CHALLENGER_FEATURES = ("dd240", "b20", "down_share60", "qs20", "rho60")
ALL_FEATURES = CORE_FEATURES + CHALLENGER_FEATURES
MODEL_CANDIDATES = ("logistic_regression", "gradient_boosting")
# Frozen, bounded feature specifications. Both primary algorithms run on every specification.
MODEL_FEATURE_SPECS = {
    "core": CORE_FEATURES,
    "core_plus_dd240": CORE_FEATURES + ("dd240",),
    "core_plus_b20": CORE_FEATURES + ("b20",),
    "core_plus_down_share60": CORE_FEATURES + ("down_share60",),
    "core_plus_qs20": CORE_FEATURES + ("qs20",),
    "core_plus_rho60": CORE_FEATURES + ("rho60",),
}
# The simple directional baseline uses the latest completed five-session block.
SIGN_BASELINE_FEATURE = "r_0_5"
FEATURE_DEFINITIONS = {
"r_0_5": ("core","statistical_structure","Mean constituent simple return over latest 5 sessions using formation-date PIT cohort."),
"r_5_20": ("core","statistical_structure","Mean constituent simple return over non-overlapping block 5 to 20 sessions before formation."),
"r_20_60": ("core","statistical_structure","Mean constituent simple return over non-overlapping block 20 to 60 sessions before formation."),
"r_60_120": ("core","statistical_structure","Mean constituent simple return over non-overlapping block 60 to 120 sessions before formation."),
"dd240": ("challenger","explicit_mechanism","Mean constituent drawdown from each security's trailing 240-session adjusted-price high, including formation close."),
"b20": ("challenger","eda_and_statistical_structure","Share of formation-date PIT constituents with positive trailing 20-session simple return."),
"s_xs": ("core","eda_derived","Log ratio of current cross-sectional MAD of one-session constituent log returns to its trailing 60-session median for the same formation cohort."),
"v60": ("core","eda_derived","Annualized realized volatility of historical PIT equal-weight daily panel-return series over 60 sessions."),
"v20_60": ("core","statistical_structure","Ratio of 20-session to 60-session realized volatility of historical PIT equal-weight daily panel-return series."),
"down_share60": ("challenger","statistical_structure","Share of cross-sectional squared 60-session constituent returns attributable to negative returns."),
"qs20": ("challenger","statistical_structure","90th minus 10th percentile of constituent trailing 20-session simple returns."),
"rho60": ("challenger","eda_and_statistical_structure","Mean pairwise Pearson correlation of constituent daily log returns over 60 sessions; each pair requires at least 45 common observations."),
}
