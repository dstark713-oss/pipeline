# Hypothesis Registry

Last updated: 2026-12-01

Seven hypotheses remain approved for research. DM-001 has preliminary in-sample statistical evidence and remains under applicability review; none has been validated as an economically useful capability.

| ID | Category | Hypothesis | Priority | Status | Economic-value mechanism |
|---|---|---|---:|---|---|
| RC-001 | Risk Control | Volatility-state forecasting | 1 | approved | Exposure adaptation; lower loss severity |
| RC-002 | Risk Control | Changing asset dependence | 2 | approved | Preserve diversification; reduce systemic concentration |
| RC-003 | Risk Control | Activity as a risk warning | 3 | approved | Earlier exposure adjustment |
| DM-001 | Direct Monetization | Relative-return persistence | 1 | in_research | Rank/select assets with positive future relative return |
| DM-002 | Direct Monetization | Activity and future relative returns | 2 | approved | Incremental asset-selection information |
| DM-003 | Direct Monetization | Heterogeneity and selection opportunity | 3 | approved | Improve selection when future return dispersion is wider |
| DM-004 | Direct Monetization | Compensation for bearing risk | 4 | approved | Select attractive net return/risk exposures |

## DM-001 evidence note

The first user-run statistical test passed the predeclared joint full-sample criterion in 7/12 window/horizon combinations. Evidence is concentrated in 240-session formation; 60-session formation is unsupported, and 120-session results weaken in the latest diagnostic period. Available beta/volatility/VALUE controls remain positive, while group-specific future-outcome attrition and PIT trailing-VALUE selection remain to be tested.

The user approved F1, F2, and F5 for the current applicability pass. F3 (historical sector/size/common-factor extensions) and F4 (rolling temporal dynamics) are conditional/deferred, not required. Manual classification of historical tickers is explicitly excluded.

This is not a validated alpha factor, OOS predictor, or economically profitable strategy. DM-001 remains `in_research` until the approved applicability checks are run and reviewed.

## Status vocabulary
- `proposed`: drafted but not yet approved for research.
- `approved`: approved for research design; no empirical claim implied.
- `in_research`: approved experiment is being executed or its evidence/applicability is still under review.
- `supported`: evidence supports the predeclared claim within a stated scope; scope, periods, uncertainty, and limitations must be recorded.
- `rejected`: evidence fails the predeclared claim.
- `inconclusive`: evidence is insufficient or unstable.
- `deprecated`: no longer active; preserve the reason.

## Evidence and promotion rules
- `supported` is not universal proof and must include scope, periods, uncertainty, and limitations.
- Statistical association, predictive value, and economic value are separate gates.
- Direct Monetization requires net-of-cost evidence.
- Risk Control requires an economically meaningful baseline and cannot rely solely on reduced exposure.
- A hypothesis cannot be promoted because of favorable in-sample returns or an uncorrected significant test.

## Canonical passports
- RC-001: [Volatility state](risk_control/RC_001_volatility_state.md)
- RC-002: [Systemic dependence](risk_control/RC_002_systemic_dependence.md)
- RC-003: [Activity risk](risk_control/RC_003_activity_risk.md)
- DM-001: [Relative-return persistence](direct_monetization/DM_001_relative_return_persistence.md)
- DM-002: [Activity and relative returns](direct_monetization/DM_002_activity_relative_return.md)
- DM-003: [Heterogeneity and selection](direct_monetization/DM_003_heterogeneity_selection.md)
- DM-004: [Risk premium](direct_monetization/DM_004_risk_premium.md)
