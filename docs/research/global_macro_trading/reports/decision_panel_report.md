# Point-in-Time Decision Panel

- Generated UTC: 2026-12-08T20:50:02.101073+00:00
- Input processing version: 2026-12-09-fast-pass-v4
- Sample upper bound: 2026-12-01 inclusive
- Decision dates: 13,484
- Decision timestamp: 00:05 UTC on D
- Instruments: 17
- Calendar rows: 155,571
- Feature rows: 229,228
- Forward target rows: 687,684
- Valid target rows: 450,843
- Unresolved calendar dates: 3,211

## Calendar states

| State | Rows |
| --- | ---: |
| CLOSED_WEEKEND | 42,067 |
| EXCLUDED_POLICY | 2,916 |
| EXCLUDED_QUALITY | 615 |
| MASKED | 441 |
| NO_OBSERVATION_UNRESOLVED | 3,211 |
| OBSERVED | 106,169 |
| SPECIAL_SESSION_EXCLUDED | 152 |

## Feature eligibility

| Eligibility | Rows |
| --- | ---: |
| DATE_BASED_APPROXIMATION | 161,808 |
| UNVALIDATED_VENDOR_ROLL | 40,452 |
| VOLUME_PROXY_ONLY | 26,968 |

## Forward target statuses

| Status | Rows |
| --- | ---: |
| CONTINUITY_BREAK | 34,120 |
| NO_FUTURE_HORIZON | 584 |
| OK | 450,843 |
| PIT_UNVALIDATED_VENDOR_ROLL | 121,233 |
| VOLUME_PROXY_NO_PRICE_TARGET | 80,904 |

## Decision-time contract

- A decision on D uses only daily observations with observation_date strictly earlier than D.
- Daily bars labelled D-1 are assumed complete by 00:05 UTC on D under the accepted date-based approximation.
- For Monday decisions, completed weekend crypto candles can enter features; traditional-market features remain as-of the latest prior close and carry an explicit age.
- Feature returns and yield changes retain their exact start/end observation dates. Correlations are comparable only when the feature-change intervals match; do not pair mismatched stale intervals as if synchronized.
- Forward targets are stored separately. Their anchor is the first usable close on/after D; horizon H ends H additional usable observations later (not a certified exchange-session count). This deliberately avoids using the return into that first post-decision close.
- Yield targets are changes in basis points; other series use close-to-close returns.

## Calendar interpretation

- OBSERVED, MASKED, EXCLUDED_QUALITY, SPECIAL_SESSION_EXCLUDED and CLOSED_WEEKEND are explicit states.
- Weekday dates without a source row are NO_OBSERVATION_UNRESOLVED, not assumed holidays. Crypto weekend absences are also unresolved.
- This is a conservative calendar-status layer, not a fully certified exchange holiday calendar.

## Important limitations

- Decision timestamps are a documented daily-bar approximation, not verified historical publication timestamps.
- Same-date target closes across MOEX, US markets and crypto are not synchronized intraday; targets are strictly post-decision but their elapsed clock time differs by market.
- CNYRUBF/IMOEXF are tagged VOLUME_PROXY_ONLY: only volume/turnover fields are exposed; close-price features and price targets are suppressed.
- Yahoo continuous-futures features are tagged UNVALIDATED_VENDOR_ROLL and their predictive targets are suppressed until roll construction is validated.
- No execution price, slippage, market impact or fill assumptions are included.
- Full-sample correlations are descriptive only. Predictive selection requires time-ordered train/validation/test splits and a holdout not used for hypothesis selection.
