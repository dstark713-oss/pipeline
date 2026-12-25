# H-FP-007 — Oil-FX Transmission

## Status and scope

- Owner accepted the hypothesis on 2026-12-25.
- Implementation: frozen TEST + current proxy SIGNAL.
- Direction: LONG only.
- Target: IMOEX daily index proxy, H1–H5.
- This is not a test of MIX futures PnL, BR futures PnL, or an executable FORTS strategy.
- No historical FORTS futures price series is required or reconstructed.

## Claim

A simultaneous positive five-observation Brent return and positive five-observation CNY/RUB return (RUB weakening), when both are above their own trailing standardized baselines, contains incremental information about subsequent IMOEX proxy returns beyond the separate oil, FX and recent IMOEX effects.

The mechanism is a conditional transmission channel: higher dollar oil prices may improve the nominal ruble value of export revenue, while a weaker ruble may amplify the local-currency translation. The interaction is not assumed to be mechanically positive; it must demonstrate OOS predictive and economic value.

## Existing inputs

One local raw database only:

data/gm_dataset/global_macro.sqlite

Read-only tables:
- candles: daily OHLC and is_partial.
- instruments: source and source-symbol validation.

Required exact mappings:
| Instrument ID | Source | Symbol | Role |
|---|---|---|---|
| BRENT_FUT_YAHOO | yahoo | BZ=F | Oil proxy |
| CNYRUB_TOM | moex_iss | CNYRUB_TOM | Spot FX proxy |
| IMOEX | moex_iss | IMOEX | Target index proxy |

No network requests, API keys, refreshes, additional uploads, or database writes. The runner must block if any required source mapping, schema, or history is unavailable; it must not substitute a different instrument.

## Data quality and return construction

- Timeframe: 1d.
- Use completed bars only (is_partial=0).
- Require positive, internally consistent OHLC.
- Exclude MOEX weekend observations except the working Saturdays already recognized by the Futures Psycho dataset policy.
- Reject duplicate usable dates per instrument.
- A gap greater than four calendar days starts a new continuity segment. No return crosses a segment break.
- Five-observation log return is log(close_t / close_(t-5)) within one continuity segment.
- Each series is standardized separately using its own preceding 252 valid five-observation returns, minimum 126; the current observation is excluded from its own mean and standard deviation.
- Features are aligned by exact common observation date. No forward-fill, interpolation, or nearest-date matching.
- The common feature date is the decision timestamp at that date's close.

## Frozen feature and trigger

Let:
- z_oil = causal rolling z-score of Brent five-observation log return.
- z_fx = causal rolling z-score of CNY/RUB five-observation log return.
- z_imoex = causal rolling z-score of IMOEX five-observation log return.

Positive-quadrant interaction:

interaction = max(z_oil, 0) × max(z_fx, 0)

The interaction is set to zero unless both raw five-observation returns are strictly positive. It is missing if any required feature is missing.

The current/event LONG trigger requires all four conditions:
1. Brent five-observation log return > 0.
2. CNY/RUB five-observation log return > 0 (RUB weakening).
3. z_oil > 0.
4. z_fx > 0.

No additional discretionary filter is allowed.

## Target and model comparison

For each horizon H1–H5:
- Target is the forward simple IMOEX close-to-close return from signal-date close to the close after H usable subsequent IMOEX observations.
- A target is valid only if all observations remain within one IMOEX continuity segment.

Full model:
- intercept;
- z_oil;
- z_fx;
- z_imoex;
- positive-quadrant interaction.

Reduced baseline:
- intercept;
- z_oil;
- z_fx;
- z_imoex.

The only difference between models is the interaction term. Both are ordinary least squares models fit once on the chronological training sample. No model selection, tuning, or refitting after viewing OOS results.

## Validation

- Chronological split: first 70% of synchronized feature observations for training; final 30% for OOS.
- For each horizon H, purge the last H training observations whose target would extend into the OOS period.
- Minimum training sample: 252 valid rows.
- Minimum OOS forecast sample: 30 rows.
- Primary forecast metric: paired OOS squared-error improvement, loss_reduced - loss_full; positive means adding the interaction improves prediction.
- OOS inference: 10,000 circular moving-block bootstrap replications, block length 5 synchronized observations.
- The model's training interaction coefficient must be positive. OOS forecast-loss improvement must have positive mean and positive one-sided 95% lower bound.

## Event portfolio and economic gate

- Apply the frozen positive-quadrant trigger only in the OOS period.
- Signal is observed at the common date close; enter at the next usable IMOEX close.
- LONG only.
- Five-IMOEX-session cooldown: accept no new event whose entry position is within five subsequent IMOEX observations of the prior accepted entry. This avoids overlapping H5 event outcomes.
- For each accepted event, calculate H1–H5 returns from the entry close.
- Primary round-trip cost: 20 bps. Sensitivity: 10/20/30/50 bps.
- Benchmark: unconditional LONG IMOEX return over all eligible OOS IMOEX entry dates for the same horizon, with the same assumed round-trip cost.
- Minimum OOS events: 30.
- Event-return inference: 10,000 circular moving-block bootstrap replications, block length 5 events.
- No stops, scaling, leverage, or discretionary exits are modeled.

## Multiple-testing family and survival

One confirmatory family of 15 tests:
- H1–H5: net event return vs cash (5);
- H1–H5: net event excess vs cost-matched unconditional LONG (5);
- H1–H5: OOS forecast-loss improvement from adding the interaction (5).

Holm FWER correction: 5%.

H-FP-007 is SURVIVED only if every horizon H1–H5 passes all of:
1. Training interaction coefficient > 0.
2. OOS forecast-loss improvement mean > 0, one-sided 95% lower bound > 0, Holm-adjusted p ≤ 0.05.
3. Net event mean return > 0, one-sided 95% lower bound > 0, Holm-adjusted p ≤ 0.05.
4. Net excess over cost-matched unconditional LONG > 0, one-sided 95% lower bound > 0, Holm-adjusted p ≤ 0.05.

If fewer than 30 OOS events, fewer than 252 training rows, fewer than 30 OOS forecast rows, or required inference is unavailable, status is INSUFFICIENT. With sufficient data, failure of any required gate is KILLED.

No horizon selection, threshold adjustment, alternate lookback, cost change, or post-result rescue is permitted.

## Current proxy signal

The same feature and trigger are calculated from the latest synchronized completed observations. The runner reports:
- latest source dates and synchronization status;
- five-observation returns and causal z-scores;
- positive-quadrant trigger state;
- hypothesis verdict.

If the hypothesis is not SURVIVED, current signal is always NO_SIGNAL_HYPOTHESIS_NOT_SURVIVED. If the three source dates are not synchronized, signal is blocked. A surviving, synchronized trigger is reported as a proxy trigger pending the next IMOEX close.

Even a surviving proxy trigger is not executable. Actual FORTS contract mapping, historical contract prices, current quote, spread, liquidity, margin, multiplier, roll treatment, and Portfolio Agent compatibility remain mandatory.

## Known limitations

1. BRENT_FUT_YAHOO is Yahoo's vendor continuous-futures BZ=F series. Its contract stitching and roll behavior are not audited.
2. CNYRUB_TOM is a MOEX spot FX series, not the CNY/RUB FORTS futures contract.
3. IMOEX is an index, not MIX futures PnL.
4. The test does not model actual FORTS commissions, spread, slippage, margin, leverage, contract multiplier, or execution.
5. The rolling five-observation returns are observation-count based; holidays and differing market calendars mean they are not identical calendar-day windows.
6. Exact common-date alignment reduces asynchronous-close problems but may reduce sample size.
7. Historical data revisions and source corrections are not represented as point-in-time vintages.
8. A proxy result cannot authorize a trade.

## Outputs

- Runner: scripts/futures_psycho/experiments/07_run_hfp007_oil_fx_transmission.py
- Human-readable owner-run report: docs/futures_psycho/HFP007_OIL_FX_TRANSMISSION_REPORT.md
- Local machine output only: data/futures_psycho/hfp007_oil_fx_transmission_results.json (gitignored; never commit).
