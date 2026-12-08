# Portfolio quantitative hypothesis sprint — unified run

- One invocation executes 1A, 1B and 2A using shared PIT panel, feature, adjusted-price and target loads.
- No model training, Ridge refit, portfolio construction, sizing or trading simulation.
- All returns are adjusted-close log returns; dividend reinvestment and execution costs are not modelled.
- Hypotheses are evaluated independently. A PASS in one does not override a REJECT/INCONCLUSIVE in another.

## Shared data and execution

- PIT panel: 203,953 rows, 5,501 dates.
- Shared target reconstruction: 407,906 rows across H5/H20.
- Source calendar: 5,751 sessions.
- Ridge OOS audit previously passed; final_lockbox remains excluded.

## 1A — RS/Ridge agreement


- Scope: historical per-security OOS Ridge Target B / H20 predictions, wf1–wf4 only.
- final_lockbox excluded. No Ridge training, refit, or model modification.
- Primary outcome: H20 relative log return versus the same-date valid PIT TOP50 cohort median.
- Selection: top 10 by frozen RS 240/60 rank and top 10 by OOS Ridge prediction, both within the same date-specific complete-case OOS cohort.

### Artifact and sample

- Prediction rows: 88,880
- Signal dates: 1,904
- Unique securities: 116
- Date range: 2016-01-13 to 2024-10-10
- Mean common-case candidate count per date: 46.68
- Mean PIT cohort size on signal dates: 50.00
- Mean OOS candidate coverage of PIT cohort: 93.4%
- Reconstructed Target B percentile matches: 88,880/88,880
- Maximum absolute Target B label difference: 0
- Dates with all three primary groups present (BOTH, RS-only, Ridge-only): 1,899/1,904 (99.7%)
- Mean TOP10 overlap: 6.68 securities; median 7; range 2–10

##### Fold coverage

| Fold | Prediction rows | Signal dates | Matched primary dates | Matched coverage |
|---|---:|---:|---:|---:|
| wf1 | 25,309 | 549 | 546 | 99.5% |
| wf2 | 26,944 | 550 | 549 | 99.8% |
| wf3 | 18,424 | 395 | 394 | 99.7% |
| wf4 | 18,203 | 410 | 410 | 100.0% |

### Four-way partition outcomes

Relative returns are log returns less the full valid PIT TOP50 cohort median for the same formation date. The date-weighted column gives each signal date equal weight; the row-weighted columns give each security observation equal weight.

| Group | Security rows | Dates | Mean relative return (rows) | Median (rows) | Positive share | Mean relative return (date-weighted) | Mean Target B percentile (date-weighted) |
|---|---:|---:|---:|---:|---:|---:|---:|
| both | 12,717 | 1,904 | +0.875% | +0.256% | 52.0% | +0.892% | 0.5264 |
| rs_only | 6,323 | 1,899 | +0.952% | +0.124% | 51.0% | +0.864% | 0.5238 |
| ridge_only | 6,323 | 1,899 | +1.704% | +1.160% | 59.3% | +1.712% | 0.5678 |
| neither | 63,517 | 1,904 | +0.183% | -0.079% | 48.6% | +0.171% | 0.5026 |

### Primary paired date-level contrasts

Both contrasts use the same matched set of dates: each of BOTH, RS-only and Ridge-only must contain at least one security on that date. Newey–West uses 20-session lags on the full source-session calendar within each fold and does not bridge the long gap between wf3 and wf4. Circular block bootstrap uses 5,000 replicates of 20-session blocks independently within each chronological fold, then combines fold estimates using matched-date counts.

| Contrast | Matched dates | Mean difference | Newey–West 95% CI | HAC p | Holm p (2 tests) | Circular block 95% CI | Bootstrap share > 0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| BOTH − RS-only | 1,899 | +0.025% | [-0.950%, +1.000%] | 0.95975 | 0.95975 | [-0.940%, +1.039%] | 51.8% |
| BOTH − Ridge-only | 1,899 | -0.823% | [-1.608%, -0.038%] | 0.03997 | 0.07994 | [-1.567%, -0.070%] | 1.7% |

##### Fold-level primary contrasts

| Fold | Matched dates | BOTH mean | RS-only mean | Ridge-only mean | BOTH − RS-only | BOTH − Ridge-only |
|---|---:|---:|---:|---:|---:|---:|
| wf1 | 546 | +0.760% | +1.169% | +1.453% | -0.410% | -0.694% |
| wf2 | 549 | +1.179% | -0.103% | +1.024% | +1.281% | +0.155% |
| wf3 | 394 | +1.293% | +2.257% | +2.687% | -0.964% | -1.394% |
| wf4 | 410 | +0.288% | +0.416% | +2.043% | -0.127% | -1.755% |

### Interpretation and limitations

- Target B is a future cross-sectional percentile, not a raw return. The script independently reconstructs that percentile from the frozen PIT cohort and checks it against every stored Stage 4 label. The primary economic outcome is the corresponding H20 relative log return, reconstructed with the existing Stage 1 target builder and full PIT cohort median.
- Selection uses only the stored OOS Ridge prediction and exact-date frozen RS rank. Neither target_value nor any future outcome is used to select securities.
- Both selectors are ranked inside the common complete-case OOS prediction cohort. This avoids giving either selector securities for which the other selector has no OOS score; mean cohort size and matched-date coverage are reported.
- Outcomes use adjusted closes and do not reinvest cash dividends. This is a selector-information test, not a net portfolio return or execution simulation.
- Folds wf3 and wf4 are separated by a long calendar gap. HAC and bootstrap inference are calculated fold-by-fold; no artificial adjacency is created across that gap.
- Positive historical results do not validate current 2026 Ridge performance. The OOS sample ends 2024-10-10.

### Verdict

**REJECT**

At least one pooled primary contrast is non-positive. The predeclared incremental-information claim is not supported.

## 1B — RS rank displacement

**Verdict: REJECT**
- Sample: 317,638 security-date-horizon rows; 155 securities; 2005-01-18 to 2026-12-03.
- Movement counts (security-date-horizon rows): {'deteriorating': 118468, 'improving': 118534, 'stable': 80636}.
- Current rank bands (security-date-horizon rows): {'11-25': 105910, '26-50': 113958, 'TOP10': 97770}.
- TOP10 transitions over 5 sessions: {'current_top10': 48885, 'prior_top10': 48869, 'persistent': 44345, 'entries': 4540, 'exits': 4524}.
- Mean number of rank bands with all three movement classes on a date: 2.15.
- Rank01 is ordered so 1.0 is strongest. Ordinal rank is reconstructed cross-sectionally; displacement = rank(t−5) − rank(t), so positive means improving.
- Within each date and rank band, H20/H5 outcomes are averaged by movement class. Date-level contrasts then equally average eligible rank bands.
- Dependence controls: Newey–West lag 20; circular block length 20 sessions; 5,000 bootstrap replicates.

| Horizon | Contrast | Dates | Mean difference | NW 95% CI | Bootstrap 95% CI | Bootstrap share > 0 |
|---:|---|---:|---:|---:|---:|---:|
| H5 | Improving − stable | 4834 | -0.093% | [-0.209%, +0.024%] | [-0.208%, +0.021%] | 5.4% |
| H5 | Improving − deteriorating | 4834 | -0.069% | [-0.197%, +0.059%] | [-0.199%, +0.057%] | 15.0% |
| H20 | Improving − stable | 4754 | -0.603% | [-0.908%, -0.298%] | [-0.914%, -0.311%] | 0.0% |
| H20 | Improving − deteriorating | 4754 | -0.138% | [-0.398%, +0.122%] | [-0.399%, +0.121%] | 14.6% |

### H20 chronological periods

| Contrast | Q1 | Q2 | Q3 | Q4 |
|---|---:|---:|---:|---:|
| improving_minus_stable | -1.382% | -0.831% | -0.138% | -0.062% |
| improving_minus_deteriorating | -0.062% | -0.343% | -0.114% | -0.027% |

## 2A — broad selloff / panel rebound

**Verdict: REJECT**
- Source panel dates: 2004-01-05 to 2026-12-08; valid daily panel returns: 3,084.
- Mean daily constituent coverage: 98.2%.
- Equal-weight panel return uses prior-session PIT membership, arithmetic equal-weight constituent returns expressed as log returns, and requires at least 40 names and 80% coverage.
- Dependence controls: Newey–West lag 20; circular block length 20 sessions; 5,000 bootstrap replicates.
- Extreme state: expanding historical bottom 10% threshold, with 252 valid historical observations before classification.
- Event cooldown: 20 sessions; minimum independent primary events for support: 20.

| State | Extreme days | Cooldown episodes | Episode mean | Daily-state mean | Median | P(positive) | P05 | P10 | Downside frequency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| trailing 5 / forward 5 | 414 | 72 | -0.527% | -0.164% | +0.208% | 52.9% | -7.726% | -5.255% | 47.1% |
| trailing 20 / forward 20 | 415 | 42 | +0.244% | +0.450% | +0.166% | 51.3% | -13.502% | -9.888% | 48.7% |

### Trailing 5-session selloff: forward H5 comparisons

| Comparison | Mean extreme | Mean control | Difference | NW 95% CI | Block bootstrap 95% CI | Bootstrap share > 0 |
|---|---:|---:|---:|---:|---:|---:|
| Extreme − ordinary negative | -0.164% | -0.201% | +0.037% | [-0.514%, +0.588%] | [-0.519%, +0.613%] | 56.2% |
| Extreme − unconditional | -0.164% | +0.082% | -0.247% | [-0.751%, +0.258%] | [-0.756%, +0.285%] | 17.9% |

Chronological period contrasts:

| Contrast | Q1 | Q2 | Q3 | Q4 |
|---|---:|---:|---:|---:|
| Extreme − ordinary negative | — | — | +0.486% | +0.096% |
| Extreme − unconditional | — | — | +0.130% | -0.200% |

### Trailing 20-session selloff: forward H20 comparisons

| Comparison | Mean extreme | Mean control | Difference | NW 95% CI | Block bootstrap 95% CI | Bootstrap share > 0 |
|---|---:|---:|---:|---:|---:|---:|
| Extreme − ordinary negative | +0.450% | +0.568% | -0.118% | [-2.415%, +2.179%] | [-2.397%, +2.179%] | 46.5% |
| Extreme − unconditional | +0.450% | +0.420% | +0.030% | [-2.036%, +2.096%] | [-2.076%, +2.139%] | 51.7% |

Chronological period contrasts:

| Contrast | Q1 | Q2 | Q3 | Q4 |
|---|---:|---:|---:|---:|
| Extreme − ordinary negative | — | — | +1.859% | +1.060% |
| Extreme − unconditional | — | — | +1.992% | +0.123% |

## Combined disposition

| Hypothesis | Result |
|---|---|
| 1A | REJECT |
| 1B | REJECT |
| 2A | REJECT |

No hypothesis is promoted into a portfolio position by this report. Any candidate selection, portfolio construction or sizing remains a separate approval step.

## Reproduction

    python -m unittest scripts.portfolio.test_ridge_1a_unit scripts.portfolio.test_hypothesis_sprint_unit -v
    python scripts/portfolio/run_hypothesis_sprint.py

Only this Markdown report is written. Source Parquet/SQLite/model artifacts are read-only.
