# H6 M1 — non-OOS period availability audit

- Generated UTC: 2026-12-21T14:23:20.728578+00:00
- Decision dates: 13,484
- No PCA/GMM fitting, OOS model evaluation or realized target-return calculation was performed.
- Counts are potential profile observations before posterior weighting and state-specific support.

## Model-input availability

| Period | Branch | Decision dates | Eligible input dates | Eligible share |
|---|---|---:|---:|---:|
| pre_2020 | M1-A | 10,956 | 494 | 4.509% |
| pre_2020 | M1-B-K2 | 10,956 | 484 | 4.418% |
| pre_2020 | M1-B-K3 | 10,956 | 484 | 4.418% |
| 2020_2021 | M1-A | 731 | 641 | 87.688% |
| 2020_2021 | M1-B-K2 | 731 | 680 | 93.023% |
| 2020_2021 | M1-B-K3 | 731 | 680 | 93.023% |
| 2022_2023 | M1-A | 730 | 635 | 86.986% |
| 2022_2023 | M1-B-K2 | 730 | 663 | 90.822% |
| 2022_2023 | M1-B-K3 | 730 | 663 | 90.822% |
| 2024_onward | M1-A | 1,067 | 682 | 63.918% |
| 2024_onward | M1-B-K2 | 1,067 | 679 | 63.636% |
| 2024_onward | M1-B-K3 | 1,067 | 679 | 63.636% |

## Profile candidate availability

Detailed instrument × horizon counts are in period_profile_observation_availability.csv.
The table reports the intersection of eligible model-input dates and continuity-safe future-target availability.
These counts are upper bounds before posterior weights, state-specific ESS, profile uncertainty and the final local support gates.

## Interpretation boundary

This is a non-OOS availability audit. It does not choose period support minima, evaluate state quality, inspect realized future returns, fit PCA/GMM, or create a survival verdict. Period minima must be selected from these availability counts before OOS profile results are reviewed.
