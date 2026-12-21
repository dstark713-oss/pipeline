# H6 M1 — local profile stability gates

- Profile cells: 200
- Local stability passes: 70
- Period excess is the OOS posterior-weighted mean of realized target minus the corresponding fold's purged unconditional train-fold mean.
- Period ESS is computed from OOS posterior weights and realized-target-available observations only.
- Positive contribution is ESS_period × max(conditional excess mean, 0); the largest period share must be <= 60%.
- At least three periods must have ESS >= 60; at least two supported periods must share a non-zero direction.
- The 2024-onward state-profile forecast is the OOS posterior-weighted mixture of fold-specific purged train state means. It passes only when its relative MSE increase over the unconditional train-fold-mean forecast is <= 5%.
- This module reports local profile gates only. It does not apply Holm significance or assign branch-level SURVIVED/KILLED verdicts.

| Branch | K | Profile cells | Local passes |
|---|---:|---:|---:|
| M1-A | 2 | 40 | 10 |
| M1-A | 3 | 60 | 16 |
| M1-B | 2 | 40 | 17 |
| M1-B | 3 | 60 | 27 |
