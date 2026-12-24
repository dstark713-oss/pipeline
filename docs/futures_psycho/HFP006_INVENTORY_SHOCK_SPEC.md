# H-FP-006 — Inventory Shock Continuation

## Owner-approved implementation revision

On 2026-12-24 the owner replaced the EIA API + WPSR vintage/archive implementation with:
- one manually downloaded weekly inventory CSV at `data/futures_psycho/us-crude-oil-stocks.csv`;
- the existing Yahoo Brent series already stored in `data/gm_dataset/global_macro.sqlite`;
- a fixed calendar publication/entry convention instead of parsing individual WPSR publication dates.

This is an explicit design revision. The EIA API smoke test `05_check_hfp006_data_access.py` is superseded and is not required for this run.

## Claim

An unusually large seasonal-adjusted draw in U.S. commercial crude inventories contains information about subsequent LONG returns in the existing Yahoo Brent continuous-futures proxy over H1–H5, incremental to the price move spanning the assumed publication window.

This is not a test of EIA Brent spot and not a test of actual FORTS BR futures PnL.

## Inputs

1. Inventory CSV: `data/futures_psycho/us-crude-oil-stocks.csv`
   - Required columns: `date`, `crude_stocks_excl_spr`.
   - Observed preview: 2,308 rows, dates 1982-08-20 through 2026-12-18.
   - Dates are expected to be Friday week-ending dates (at least 95% must be Fridays).
   - Weekly change is calculated as current level minus prior row. Intervals longer than 10 calendar days are excluded rather than bridged.
2. Yahoo Brent: raw SQLite `data/gm_dataset/global_macro.sqlite`, table `candles`, `instrument_id='BRENT_FUT_YAHOO'`, `timeframe='1d'`.
   - Instrument metadata must confirm source `yahoo` and symbol `BZ=F`.
   - Only completed rows with valid positive OHLC are used.
   - Database is opened read-only. No download or source mutation occurs.

## Frozen feature

For each weekly observation t:
1. Weekly stock change: `ΔI_t = I_t - I_(t-1)`.
2. Seasonal expected change: median of weekly changes from the preceding five calendar years whose week-ending day-of-year is within ±14 days of t. Require at least 15 observations.
3. Seasonal residual: `e_t = ΔI_t - seasonal_median_t`.
4. Scale: `1.4826 × MAD` of the preceding 260 valid seasonal residuals, excluding t. Require all 260.
5. Shock score: `Z_t = e_t / scale_t`.
6. LONG trigger: `Z_t <= -1.0`.

No forward fill, interpolation, current observation in the seasonal baseline, or current residual in its own scale.

## Calendar timing and target

The CSV date is treated as the Friday week-ending date:
- Assumed ordinary WPSR publication: Wednesday = week-ending Friday +5 calendar days.
- Conservative fixed entry: close of the following Friday = week-ending Friday +7 calendar days. Use the first valid Yahoo daily close on or after that date.
- This fixed rule avoids parsing release archives and provides a buffer for the usual one-day holiday delay. It does not reproduce exceptional publication delays.
- Initial price reaction control: return from the last Yahoo close strictly before assumed Wednesday through the conservative Friday entry close.
- H1–H5: returns from the entry close to each of the next 1–5 usable Yahoo daily closes.
- Five-Yahoo-session cooldown: after accepting an event, suppress another event whose entry position is within five subsequent Yahoo observations; this prevents overlapping H5 cohorts.
- LONG only.

## Test and inference

- Chronological OOS: final 30% of weekly inventory observations; split date determined before event filtering.
- Primary round-trip cost: 20 bps. Sensitivity: 10/20/30/50 bps.
- Baseline: unconditional LONG holding return of the Yahoo Brent series over the same OOS date range and horizon.
- Incremental-information test: OOS regression of net event return on shock magnitude (-Z) and initial reaction; the shock coefficient must be positive after controlling for the initial move.
- Moving/circular block bootstrap: 10,000 replicates, block length five events.
- Holm FWER 5% over 15 comparisons: five horizons × (net return vs cash, net excess vs unconditional LONG, incremental shock coefficient).
- Minimum OOS event sample: 30.
- SURVIVED requires, at every H1–H5: positive net mean, positive one-sided 95% lower bound, Holm p ≤0.05; positive excess over unconditional LONG with positive lower bound and Holm p ≤0.05; positive incremental shock coefficient controlling for initial reaction, positive lower bound and Holm p ≤0.05.
- If the OOS event sample or required inference is insufficient, verdict is INSUFFICIENT. Any failed gate with sufficient data yields KILLED.
- No parameter fishing or post-result changes.

## Current signal

The same feature and Z threshold are calculated for the latest weekly CSV row. A current signal is only emitted if:
- the hypothesis has SURVIVED;
- latest inventory input is no more than 14 days old relative to the latest usable Yahoo date;
- Z ≤ -1;
- the conservative Friday entry close is the latest usable Yahoo close.

Pending entries are marked pending; missed entries expire and are never chased. KILLED/INSUFFICIENT always means NO SIGNAL.

## Known limitations

1. The inventory CSV is a current historical series, not point-in-time vintages. Historical revisions may introduce look-ahead bias.
2. The calendar publication date is an approximation, not the actual WPSR release calendar. The conservative Friday entry reduces but does not eliminate timing error.
3. Yahoo BZ=F is a vendor continuous-futures series, not spot and not verified individual BR contract history. Its stitching and roll behavior are not audited by this experiment.
4. Yahoo daily candle timestamps are stored as UTC dates without original exchange-session metadata; daily date alignment is approximate.
5. The result is proxy evidence only. A survivor still requires actual FORTS BR contract history/specifications, current quotes, spread, liquidity, margin and Portfolio Agent compatibility before any trade.

## Outputs

- Runner: `scripts/futures_psycho/experiments/06_run_hfp006_inventory_shock.py`
- Human report: `docs/futures_psycho/HFP006_INVENTORY_SHOCK_REPORT.md`
- Local machine output only: `data/futures_psycho/hfp006_inventory_shock_results.json` (gitignored; never commit).
- The inventory CSV is also local input and must not be committed.
