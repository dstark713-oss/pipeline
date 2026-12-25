# Generative Paths Prototype

- As of: **2026-12-25**
- OHLCV data through: **2026-12-25**
- Common complete OHLCV sessions: 288
- Quant union: 14 names
- Paths per world: **10,000 × 240 sessions**
- Worlds: 3
- Checkpoints: 5, 20, 60, 120, 240 days
- OHLCV load: 0.36s
- Simulation total: 16.61s
- Full script: 16.98s

## LLM assumptions

PM reasoning for the 2026-12-26 timed experimental session. Latest available market and Quant data are through 2026-12-25. RS/Ridge are healthy relative selectors, not return forecasts. The causal regime assessment remains mixed/early transition: restrictive monetary conditions and sticky inflation expectations, weaker oil-export receipts and fiscal sensitivity are adverse; improving business/investment activity and a possible future easing path are constructive. No defensible scenario probabilities are assigned. The three worlds are kept separate: (1) empirical OHLCV reference with no added drift; (2) adverse sensitivity with a modest negative common equity drift overlay and wider gaps/intraday moves; (3) constructive sensitivity with a modest positive common equity drift overlay and narrower moves. The drift overlays are explicit PM stress assumptions, not statistical estimates, not derived from Quant scores, and not forecasts. Historical block bootstrap still retains its own sample drift. Shared source-session sampling preserves observed cross-asset co-movement. This prototype does not infer a macro state, calibrate probabilities, or optimize weights. Current owner-approved portfolio is SBER 3.5%, TATN 2.5%, SBMM 94%. 10% and 20% equal-weight Quant-union portfolios are diagnostics only.

## World: mixed_empirical_reference

Mixed-regime reference. Resample observed joint OHLCV feature vectors without additional directional drift or scale change. Inherits historical sample drift and is not a forecast.

- Explicit probability: not assigned
- Average block length: 10.0 sessions
- SBMM net annual yield: 13.00%
- Runtime: 5.91s

### Portfolio outcomes

| Allocation | Horizon | Mean | Median | P05 | P95 | Median MDD | P05 MDD |
|---|---:|---:|---:|---:|---:|---:|---:|
| current_owner_approved | 5D | 0.22% | 0.23% | -0.09% | 0.52% | -0.03% | -0.23% |
| current_owner_approved | 20D | 0.89% | 0.89% | 0.30% | 1.49% | -0.09% | -0.41% |
| current_owner_approved | 60D | 2.71% | 2.68% | 1.73% | 3.75% | -0.23% | -0.46% |
| current_owner_approved | 120D | 5.51% | 5.46% | 4.19% | 6.99% | -0.34% | -0.51% |
| current_owner_approved | 240D | 11.39% | 11.26% | 9.63% | 13.65% | -0.39% | -0.60% |
| diagnostic_equal_quant_10pct_equity | 5D | 0.23% | 0.24% | -0.29% | 0.71% | -0.08% | -0.48% |
| diagnostic_equal_quant_10pct_equity | 20D | 0.92% | 0.89% | -0.17% | 2.01% | -0.25% | -0.88% |
| diagnostic_equal_quant_10pct_equity | 60D | 2.78% | 2.74% | 0.92% | 4.79% | -0.51% | -1.17% |
| diagnostic_equal_quant_10pct_equity | 120D | 5.66% | 5.52% | 3.08% | 8.62% | -0.80% | -1.34% |
| diagnostic_equal_quant_10pct_equity | 240D | 11.79% | 11.50% | 8.16% | 16.38% | -0.99% | -1.59% |
| diagnostic_equal_quant_20pct_equity | 5D | 0.21% | 0.24% | -0.81% | 1.18% | -0.26% | -1.15% |
| diagnostic_equal_quant_20pct_equity | 20D | 0.86% | 0.81% | -1.32% | 3.05% | -0.68% | -2.21% |
| diagnostic_equal_quant_20pct_equity | 60D | 2.60% | 2.53% | -1.12% | 6.64% | -1.48% | -3.23% |
| diagnostic_equal_quant_20pct_equity | 120D | 5.34% | 5.05% | 0.16% | 11.24% | -2.00% | -3.90% |
| diagnostic_equal_quant_20pct_equity | 240D | 11.23% | 10.65% | 3.98% | 20.42% | -2.66% | -4.53% |

### SBMM zeroing stress by allocation

| Allocation | Horizon | Mean return after zeroing | P05 | P95 |
|---|---:|---:|---:|---:|
| current_owner_approved | 5D | -94.01% | -94.32% | -93.71% |
| current_owner_approved | 20D | -94.02% | -94.62% | -93.42% |
| current_owner_approved | 60D | -94.07% | -95.04% | -93.02% |
| current_owner_approved | 120D | -94.12% | -95.45% | -92.64% |
| current_owner_approved | 240D | -94.21% | -95.97% | -91.96% |
| diagnostic_equal_quant_10pct_equity | 5D | -89.99% | -90.50% | -89.51% |
| diagnostic_equal_quant_10pct_equity | 20D | -89.96% | -91.05% | -88.87% |
| diagnostic_equal_quant_10pct_equity | 60D | -89.88% | -91.74% | -87.86% |
| diagnostic_equal_quant_10pct_equity | 120D | -89.73% | -92.32% | -86.78% |
| diagnostic_equal_quant_10pct_equity | 240D | -89.32% | -92.95% | -84.73% |
| diagnostic_equal_quant_20pct_equity | 5D | -79.98% | -81.01% | -79.01% |
| diagnostic_equal_quant_20pct_equity | 20D | -79.92% | -82.10% | -77.73% |
| diagnostic_equal_quant_20pct_equity | 60D | -79.76% | -83.48% | -75.73% |
| diagnostic_equal_quant_20pct_equity | 120D | -79.46% | -84.63% | -73.55% |
| diagnostic_equal_quant_20pct_equity | 240D | -78.64% | -85.90% | -69.46% |

### Instrument outcomes

| Instrument | 5D median | 20D median | 60D median | 120D median | 240D median |
|---|---:|---:|---:|---:|---:|
| CNRU | 0.50% | 2.09% | 5.33% | 10.77% | 23.54% |
| DOMRF | 0.43% | 1.67% | 4.76% | 9.34% | 19.91% |
| FESH | 0.51% | 1.86% | 6.28% | 12.47% | 27.24% |
| FLOT | -0.30% | -1.57% | -2.91% | -4.85% | -8.67% |
| GAZP | -0.46% | -2.09% | -6.72% | -12.81% | -23.75% |
| HYDR | 0.40% | 1.82% | 5.16% | 10.76% | 22.97% |
| LKOH | -0.19% | -1.35% | -2.12% | -3.05% | -5.02% |
| NVTK | -0.35% | -2.07% | -5.45% | -10.18% | -19.36% |
| OZON | 0.02% | -0.55% | -2.65% | -5.88% | -11.14% |
| POSI | -0.04% | 0.52% | 2.90% | 6.07% | 13.07% |
| ROSN | -0.78% | -2.93% | -6.43% | -11.13% | -20.34% |
| SBER | -0.15% | -0.25% | -1.40% | -3.58% | -7.37% |
| SIBN | -0.18% | -0.55% | -0.74% | -0.70% | -0.61% |
| TATN | -0.04% | -1.09% | -2.26% | -3.33% | -5.81% |

## World: adverse_regime_sensitivity

Adverse sensitivity, not a forecast: sticky inflation/restrictive financing and weaker export/fiscal conditions are represented by a common equity drift overlay of -0.00035 log points per session (about -8.1% over 240 sessions before sampled OHLCV returns), with overnight gaps and intraday moves widened 25% and wicks 15%.

- Explicit probability: not assigned
- Average block length: 10.0 sessions
- SBMM net annual yield: 13.00%
- Runtime: 5.40s

### Portfolio outcomes

| Allocation | Horizon | Mean | Median | P05 | P95 | Median MDD | P05 MDD |
|---|---:|---:|---:|---:|---:|---:|---:|
| current_owner_approved | 5D | 0.21% | 0.22% | -0.17% | 0.56% | -0.05% | -0.34% |
| current_owner_approved | 20D | 0.86% | 0.85% | 0.15% | 1.60% | -0.14% | -0.58% |
| current_owner_approved | 60D | 2.60% | 2.57% | 1.44% | 3.90% | -0.33% | -0.65% |
| current_owner_approved | 120D | 5.27% | 5.19% | 3.73% | 7.13% | -0.48% | -0.76% |
| current_owner_approved | 240D | 10.92% | 10.72% | 8.97% | 13.57% | -0.54% | -0.89% |
| diagnostic_equal_quant_10pct_equity | 5D | 0.22% | 0.23% | -0.41% | 0.80% | -0.13% | -0.65% |
| diagnostic_equal_quant_10pct_equity | 20D | 0.88% | 0.86% | -0.43% | 2.26% | -0.35% | -1.18% |
| diagnostic_equal_quant_10pct_equity | 60D | 2.67% | 2.60% | 0.42% | 5.18% | -0.74% | -1.62% |
| diagnostic_equal_quant_10pct_equity | 120D | 5.42% | 5.24% | 2.30% | 9.13% | -1.08% | -1.92% |
| diagnostic_equal_quant_10pct_equity | 240D | 11.31% | 10.83% | 7.17% | 17.00% | -1.33% | -2.26% |
| diagnostic_equal_quant_20pct_equity | 5D | 0.19% | 0.22% | -1.06% | 1.36% | -0.35% | -1.46% |
| diagnostic_equal_quant_20pct_equity | 20D | 0.79% | 0.74% | -1.83% | 3.55% | -0.89% | -2.83% |
| diagnostic_equal_quant_20pct_equity | 60D | 2.39% | 2.24% | -2.11% | 7.41% | -2.05% | -4.32% |
| diagnostic_equal_quant_20pct_equity | 120D | 4.84% | 4.50% | -1.39% | 12.27% | -2.72% | -5.27% |
| diagnostic_equal_quant_20pct_equity | 240D | 10.28% | 9.32% | 1.99% | 21.65% | -3.63% | -6.22% |

### SBMM zeroing stress by allocation

| Allocation | Horizon | Mean return after zeroing | P05 | P95 |
|---|---:|---:|---:|---:|
| current_owner_approved | 5D | -94.02% | -94.40% | -93.67% |
| current_owner_approved | 20D | -94.06% | -94.77% | -93.31% |
| current_owner_approved | 60D | -94.18% | -95.34% | -92.88% |
| current_owner_approved | 120D | -94.36% | -95.91% | -92.50% |
| current_owner_approved | 240D | -94.69% | -96.64% | -92.03% |
| diagnostic_equal_quant_10pct_equity | 5D | -90.00% | -90.63% | -89.42% |
| diagnostic_equal_quant_10pct_equity | 20D | -89.99% | -91.30% | -88.62% |
| diagnostic_equal_quant_10pct_equity | 60D | -89.99% | -92.23% | -87.48% |
| diagnostic_equal_quant_10pct_equity | 120D | -89.98% | -93.09% | -86.26% |
| diagnostic_equal_quant_10pct_equity | 240D | -89.80% | -93.94% | -84.11% |
| diagnostic_equal_quant_20pct_equity | 5D | -80.00% | -81.26% | -78.83% |
| diagnostic_equal_quant_20pct_equity | 20D | -79.99% | -82.61% | -77.23% |
| diagnostic_equal_quant_20pct_equity | 60D | -79.97% | -84.47% | -74.95% |
| diagnostic_equal_quant_20pct_equity | 120D | -79.95% | -86.19% | -72.52% |
| diagnostic_equal_quant_20pct_equity | 240D | -79.59% | -87.89% | -68.22% |

### Instrument outcomes

| Instrument | 5D median | 20D median | 60D median | 120D median | 240D median |
|---|---:|---:|---:|---:|---:|
| CNRU | 0.55% | 2.27% | 5.21% | 9.28% | 18.22% |
| DOMRF | 0.38% | 1.38% | 3.61% | 7.24% | 15.46% |
| FESH | 0.44% | 1.79% | 5.48% | 11.58% | 24.29% |
| FLOT | -0.53% | -2.56% | -5.27% | -9.69% | -17.84% |
| GAZP | -0.74% | -3.33% | -10.24% | -19.73% | -35.16% |
| HYDR | 0.28% | 1.56% | 4.58% | 8.90% | 18.15% |
| LKOH | -0.42% | -2.21% | -4.37% | -7.71% | -14.82% |
| NVTK | -0.64% | -3.20% | -8.32% | -16.40% | -29.50% |
| OZON | -0.11% | -1.55% | -5.60% | -10.96% | -21.00% |
| POSI | -0.07% | 0.12% | 1.69% | 3.16% | 6.28% |
| ROSN | -1.14% | -4.26% | -9.07% | -17.19% | -31.04% |
| SBER | -0.32% | -1.02% | -3.86% | -8.37% | -16.68% |
| SIBN | -0.33% | -1.21% | -2.54% | -4.80% | -8.53% |
| TATN | -0.29% | -1.81% | -3.97% | -7.76% | -15.07% |

## World: constructive_transition_sensitivity

Constructive sensitivity, not a forecast: improving activity and a possible easing in financing conditions are represented by a common equity drift overlay of +0.00025 log points per session (about +6.2% over 240 sessions before sampled OHLCV returns), with gaps/intraday moves compressed 10% and wicks 10%.

- Explicit probability: not assigned
- Average block length: 10.0 sessions
- SBMM net annual yield: 13.00%
- Runtime: 5.29s

### Portfolio outcomes

| Allocation | Horizon | Mean | Median | P05 | P95 | Median MDD | P05 MDD |
|---|---:|---:|---:|---:|---:|---:|---:|
| current_owner_approved | 5D | 0.23% | 0.23% | -0.05% | 0.50% | -0.02% | -0.19% |
| current_owner_approved | 20D | 0.92% | 0.92% | 0.38% | 1.46% | -0.07% | -0.35% |
| current_owner_approved | 60D | 2.81% | 2.79% | 1.93% | 3.75% | -0.20% | -0.39% |
| current_owner_approved | 120D | 5.70% | 5.66% | 4.46% | 7.08% | -0.28% | -0.44% |
| current_owner_approved | 240D | 11.74% | 11.61% | 10.06% | 13.88% | -0.33% | -0.52% |
| diagnostic_equal_quant_10pct_equity | 5D | 0.24% | 0.25% | -0.23% | 0.66% | -0.07% | -0.40% |
| diagnostic_equal_quant_10pct_equity | 20D | 0.96% | 0.94% | -0.04% | 1.96% | -0.20% | -0.78% |
| diagnostic_equal_quant_10pct_equity | 60D | 2.91% | 2.86% | 1.23% | 4.73% | -0.45% | -0.99% |
| diagnostic_equal_quant_10pct_equity | 120D | 5.92% | 5.84% | 3.50% | 8.68% | -0.69% | -1.14% |
| diagnostic_equal_quant_10pct_equity | 240D | 12.26% | 12.04% | 8.84% | 16.48% | -0.86% | -1.34% |
| diagnostic_equal_quant_20pct_equity | 5D | 0.23% | 0.25% | -0.70% | 1.08% | -0.21% | -1.00% |
| diagnostic_equal_quant_20pct_equity | 20D | 0.94% | 0.91% | -1.05% | 2.94% | -0.59% | -1.97% |
| diagnostic_equal_quant_20pct_equity | 60D | 2.86% | 2.78% | -0.49% | 6.51% | -1.30% | -2.79% |
| diagnostic_equal_quant_20pct_equity | 120D | 5.85% | 5.69% | 1.02% | 11.37% | -1.72% | -3.28% |
| diagnostic_equal_quant_20pct_equity | 240D | 12.18% | 11.73% | 5.34% | 20.61% | -2.30% | -3.87% |

### SBMM zeroing stress by allocation

| Allocation | Horizon | Mean return after zeroing | P05 | P95 |
|---|---:|---:|---:|---:|
| current_owner_approved | 5D | -94.00% | -94.28% | -93.73% |
| current_owner_approved | 20D | -93.99% | -94.54% | -93.46% |
| current_owner_approved | 60D | -93.97% | -94.85% | -93.03% |
| current_owner_approved | 120D | -93.93% | -95.17% | -92.55% |
| current_owner_approved | 240D | -93.86% | -95.55% | -91.72% |
| diagnostic_equal_quant_10pct_equity | 5D | -89.98% | -90.45% | -89.56% |
| diagnostic_equal_quant_10pct_equity | 20D | -89.92% | -90.92% | -88.92% |
| diagnostic_equal_quant_10pct_equity | 60D | -89.75% | -91.43% | -87.93% |
| diagnostic_equal_quant_10pct_equity | 120D | -89.47% | -91.89% | -86.71% |
| diagnostic_equal_quant_10pct_equity | 240D | -88.85% | -92.27% | -84.63% |
| diagnostic_equal_quant_20pct_equity | 5D | -79.97% | -80.90% | -79.12% |
| diagnostic_equal_quant_20pct_equity | 20D | -79.84% | -81.83% | -77.84% |
| diagnostic_equal_quant_20pct_equity | 60D | -79.50% | -82.86% | -75.85% |
| diagnostic_equal_quant_20pct_equity | 120D | -78.94% | -83.78% | -73.43% |
| diagnostic_equal_quant_20pct_equity | 240D | -77.70% | -84.53% | -69.26% |

### Instrument outcomes

| Instrument | 5D median | 20D median | 60D median | 120D median | 240D median |
|---|---:|---:|---:|---:|---:|
| CNRU | 0.62% | 2.56% | 6.72% | 12.91% | 27.12% |
| DOMRF | 0.49% | 1.91% | 5.44% | 11.63% | 25.09% |
| FESH | 0.61% | 2.31% | 6.76% | 14.46% | 30.82% |
| FLOT | -0.17% | -0.88% | -0.87% | -1.40% | -2.57% |
| GAZP | -0.40% | -1.56% | -4.69% | -8.77% | -17.35% |
| HYDR | 0.28% | 1.79% | 6.29% | 12.81% | 26.92% |
| LKOH | -0.04% | -0.70% | -0.32% | 0.28% | 0.77% |
| NVTK | -0.12% | -1.37% | -3.05% | -5.95% | -12.40% |
| OZON | 0.11% | -0.22% | -1.54% | -2.25% | -4.31% |
| POSI | 0.16% | 0.92% | 4.00% | 8.70% | 17.89% |
| ROSN | -0.58% | -1.99% | -4.04% | -7.05% | -13.28% |
| SBER | -0.00% | 0.23% | 0.13% | -0.26% | -0.88% |
| SIBN | 0.03% | 0.12% | 1.02% | 2.46% | 5.34% |
| TATN | 0.03% | -0.26% | -0.00% | 0.51% | 0.40% |

## Cross-world aggregation

Not calculated: the LLM did not assign defensible probabilities to all worlds. Worlds are shown separately and are not silently averaged.

## SBMM infrastructure stress

Separate deterministic stress: SBMM value is zeroed from day 1. No loss probability is assigned.

## Method and limitations

- One 240-session path is evaluated at 5/20/60/120/240 days; horizons are not generated separately.
- Portfolio weights are buy-and-hold from the start of the path; no periodic rebalancing is applied.
- All Quant-union instruments share the same sampled source-session indices within each world.
- The LLM JSON controls world definitions, block length, per-instrument drift/scale adjustments, cash yield and portfolio candidates.
- OHLCV bootstrap is empirical and conditional on the supplied transformations; it is not a validated forecast.
- Simulation count reduces Monte Carlo error, not model uncertainty or structural-break risk.
- Worlds without explicit probabilities remain separate; no implicit equal weighting.
- No automatic allocation choice is made. The script reports the candidates supplied in the LLM JSON.

