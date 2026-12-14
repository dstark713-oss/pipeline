# Point-in-Time Decision Panel

- Generated UTC: 2026-12-14T10:25:38.224302+00:00
- Input processing version: 2026-12-14-mox-working-saturday-v5
- Sample upper bound: 2026-12-01 inclusive
- Decision dates: 13,484
- Decision timestamp: 00:05 UTC on D
- Instruments: 17
- Calendar rows: 155,571
- Feature rows: 229,228
- Forward target rows: 916,912
- Forward horizons (usable observations): 1, 5, 20, 60
- Strictly OK target rows: 456,200
- Commodity target rows under VENDOR_CONTINUOUS_ASSUMPTION: 71,035
- Unresolved calendar dates: 3,211

## Calendar states

| State | Rows |
| --- | ---: |
| CLOSED_WEEKEND | 42,067 |
| EXCLUDED_POLICY | 2,916 |
| EXCLUDED_QUALITY | 615 |
| MASKED | 441 |
| NO_OBSERVATION_UNRESOLVED | 3,211 |
| OBSERVED | 106,199 |
| SPECIAL_SESSION_EXCLUDED | 122 |

## Feature eligibility

| Eligibility | Rows |
| --- | ---: |
| DATE_BASED_APPROXIMATION | 161,808 |
| UNVALIDATED_VENDOR_ROLL | 40,452 |
| VOLUME_PROXY_ONLY | 26,968 |

## Crypto weekend feature

- Valid Friday-to-Sunday crypto weekend returns: 1,110

| Status | Rows |
| --- | ---: |
| NOT_CRYPTO | 202,260 |
| NOT_MONDAY | 23,116 |
| OK | 1,110 |
| WEEKEND_DATA_UNAVAILABLE | 2,742 |

## Forward target statuses

| Status | Rows |
| --- | ---: |
| CONTINUITY_BREAK | 65,536 |
| NO_FUTURE_HORIZON | 1,761 |
| NO_PRIOR_ANCHOR | 214,508 |
| OK | 456,200 |
| VENDOR_CONTINUOUS_ASSUMPTION | 71,035 |
| VOLUME_PROXY_NO_PRICE_TARGET | 107,872 |

## Decision-time contract

- A decision on D uses only daily observations with observation_date strictly earlier than D.
- Daily bars labelled D-1 are assumed complete by 00:05 UTC on D under the accepted date-based approximation.
- For Monday decisions, completed weekend crypto candles can enter features; traditional-market features remain as-of the latest prior close and carry an explicit age.
- A separate Monday-only crypto weekend return measures Friday close to Sunday close. It is populated only when Friday, Saturday and Sunday are all usable and share one continuity segment; exact interval endpoints are stored. The ordinary daily crypto return is unchanged.
- Feature returns and yield changes retain their exact start/end observation dates. Correlations are comparable only when the feature-change intervals match; do not pair mismatched stale intervals as if synchronized.
- Forward targets are stored separately. Their anchor is the last usable close strictly before D; horizon H ends at the H-th usable close on/after D. Thus H=1 includes the first complete post-decision close-to-close move. H counts usable observations, not certified exchange sessions.
- Yield targets are changes in basis points; other series use close-to-close returns.

## Calendar interpretation

- OBSERVED, MASKED, EXCLUDED_QUALITY, SPECIAL_SESSION_EXCLUDED and CLOSED_WEEKEND are explicit states.
- Weekday dates without a source row are NO_OBSERVATION_UNRESOLVED, not assumed holidays. Crypto weekend absences are also unresolved.
- This is a conservative calendar-status layer, not a fully certified exchange holiday calendar.

## Important limitations

- Decision timestamps are a documented daily-bar approximation, not verified historical publication timestamps.
- Same-date target closes across MOEX, US markets and crypto are not synchronized intraday; targets are strictly post-decision but their elapsed clock time differs by market.
- CNYRUBF/IMOEXF are tagged VOLUME_PROXY_ONLY: only volume/turnover fields are exposed; close-price features and price targets are suppressed.
- Yahoo continuous-futures features remain tagged UNVALIDATED_VENDOR_ROLL; forward targets are populated with status VENDOR_CONTINUOUS_ASSUMPTION under the accepted modeling assumption, not represented as verified same-contract returns or executable futures PnL.
- No execution price, slippage, market impact or fill assumptions are included.
- Full-sample correlations are descriptive only. Predictive selection requires time-ordered train/validation/test splits and a holdout not used for hypothesis selection.
