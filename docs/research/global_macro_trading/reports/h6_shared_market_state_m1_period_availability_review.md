# H6 M1 — detailed non-OOS period availability review

- Source: `C:/Users/Danil/Desktop/pipeline/data/gm_dataset/h6_shared_state/m1_period_availability/period_profile_observation_availability.csv`
- Rows validated: 240 / 240
- Scope: availability only; no PCA/GMM fitting, posterior evaluation, realized-return calculation or survival verdict.
- Counts are upper bounds before posterior weighting, state-specific ESS, profile uncertainty and support gates.

## 1. Period × branch summary

| Period | Branch | Decision dates | Eligible model dates | Eligible share | Median profile candidates | Min | Max | Zero cells | Cells below 60 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| pre_2020 | M1-A | 10,956 | 494 | 4.5% | 494 | 473 | 494 | 0 | 0 |
| pre_2020 | M1-B-K2 | 10,956 | 484 | 4.4% | 484 | 463 | 484 | 0 | 0 |
| pre_2020 | M1-B-K3 | 10,956 | 484 | 4.4% | 484 | 463 | 484 | 0 | 0 |
| 2020_2021 | M1-A | 731 | 641 | 87.7% | 641 | 641 | 641 | 0 | 0 |
| 2020_2021 | M1-B-K2 | 731 | 680 | 93.0% | 680 | 680 | 680 | 0 | 0 |
| 2020_2021 | M1-B-K3 | 731 | 680 | 93.0% | 680 | 680 | 680 | 0 | 0 |
| 2022_2023 | M1-A | 730 | 635 | 87.0% | 635 | 635 | 635 | 0 | 0 |
| 2022_2023 | M1-B-K2 | 730 | 663 | 90.8% | 663 | 663 | 663 | 0 | 0 |
| 2022_2023 | M1-B-K3 | 730 | 663 | 90.8% | 663 | 663 | 663 | 0 | 0 |
| 2024_onward | M1-A | 1,067 | 682 | 63.9% | 682 | 658 | 682 | 0 | 0 |
| 2024_onward | M1-B-K2 | 1,067 | 679 | 63.6% | 679 | 655 | 679 | 0 | 0 |
| 2024_onward | M1-B-K3 | 1,067 | 679 | 63.6% | 679 | 655 | 679 | 0 | 0 |

Interpretation: eligible share is eligible model-input dates divided by all decision dates in that period. The 60-observation column is a descriptive reference against the already-approved state-level ESS threshold, not a proposed period minimum. Raw candidate counts are not state-specific ESS.

## 2. Instrument × horizon bottlenecks

Each cell below is the potential profile observation count. These are not weighted support or effective sample sizes.

### pre_2020

| Instrument | Horizon | M1-A | M1-B-K2 | M1-B-K3 | Lowest branch |
|---|---:|---:|---:|---:|---|
| BRENT_FUT_YAHOO | H5 | 494 | 484 | 484 | M1-B-K2 |
| BRENT_FUT_YAHOO | H20 | 494 | 484 | 484 | M1-B-K2 |
| BTCUSDT_SPOT | H5 | 494 | 484 | 484 | M1-B-K2 |
| BTCUSDT_SPOT | H20 | 494 | 484 | 484 | M1-B-K2 |
| CNYRUB_TOM | H5 | 494 | 484 | 484 | M1-B-K2 |
| CNYRUB_TOM | H20 | 494 | 484 | 484 | M1-B-K2 |
| COPPER_FUT_YAHOO | H5 | 487 | 477 | 477 | M1-B-K2 |
| COPPER_FUT_YAHOO | H20 | 473 | 463 | 463 | M1-B-K2 |
| ETHUSDT_SPOT | H5 | 494 | 484 | 484 | M1-B-K2 |
| ETHUSDT_SPOT | H20 | 494 | 484 | 484 | M1-B-K2 |
| GOLD_FUT_YAHOO | H5 | 494 | 484 | 484 | M1-B-K2 |
| GOLD_FUT_YAHOO | H20 | 494 | 484 | 484 | M1-B-K2 |
| IMOEX | H5 | 494 | 484 | 484 | M1-B-K2 |
| IMOEX | H20 | 494 | 484 | 484 | M1-B-K2 |
| NASDAQ100_INDEX | H5 | 494 | 484 | 484 | M1-B-K2 |
| NASDAQ100_INDEX | H20 | 494 | 484 | 484 | M1-B-K2 |
| RGBI | H5 | 494 | 484 | 484 | M1-B-K2 |
| RGBI | H20 | 494 | 484 | 484 | M1-B-K2 |
| SP500_INDEX | H5 | 494 | 484 | 484 | M1-B-K2 |
| SP500_INDEX | H20 | 494 | 484 | 484 | M1-B-K2 |

### 2020_2021

| Instrument | Horizon | M1-A | M1-B-K2 | M1-B-K3 | Lowest branch |
|---|---:|---:|---:|---:|---|
| BRENT_FUT_YAHOO | H5 | 641 | 680 | 680 | M1-A |
| BRENT_FUT_YAHOO | H20 | 641 | 680 | 680 | M1-A |
| BTCUSDT_SPOT | H5 | 641 | 680 | 680 | M1-A |
| BTCUSDT_SPOT | H20 | 641 | 680 | 680 | M1-A |
| CNYRUB_TOM | H5 | 641 | 680 | 680 | M1-A |
| CNYRUB_TOM | H20 | 641 | 680 | 680 | M1-A |
| COPPER_FUT_YAHOO | H5 | 641 | 680 | 680 | M1-A |
| COPPER_FUT_YAHOO | H20 | 641 | 680 | 680 | M1-A |
| ETHUSDT_SPOT | H5 | 641 | 680 | 680 | M1-A |
| ETHUSDT_SPOT | H20 | 641 | 680 | 680 | M1-A |
| GOLD_FUT_YAHOO | H5 | 641 | 680 | 680 | M1-A |
| GOLD_FUT_YAHOO | H20 | 641 | 680 | 680 | M1-A |
| IMOEX | H5 | 641 | 680 | 680 | M1-A |
| IMOEX | H20 | 641 | 680 | 680 | M1-A |
| NASDAQ100_INDEX | H5 | 641 | 680 | 680 | M1-A |
| NASDAQ100_INDEX | H20 | 641 | 680 | 680 | M1-A |
| RGBI | H5 | 641 | 680 | 680 | M1-A |
| RGBI | H20 | 641 | 680 | 680 | M1-A |
| SP500_INDEX | H5 | 641 | 680 | 680 | M1-A |
| SP500_INDEX | H20 | 641 | 680 | 680 | M1-A |

### 2022_2023

| Instrument | Horizon | M1-A | M1-B-K2 | M1-B-K3 | Lowest branch |
|---|---:|---:|---:|---:|---|
| BRENT_FUT_YAHOO | H5 | 635 | 663 | 663 | M1-A |
| BRENT_FUT_YAHOO | H20 | 635 | 663 | 663 | M1-A |
| BTCUSDT_SPOT | H5 | 635 | 663 | 663 | M1-A |
| BTCUSDT_SPOT | H20 | 635 | 663 | 663 | M1-A |
| CNYRUB_TOM | H5 | 635 | 663 | 663 | M1-A |
| CNYRUB_TOM | H20 | 635 | 663 | 663 | M1-A |
| COPPER_FUT_YAHOO | H5 | 635 | 663 | 663 | M1-A |
| COPPER_FUT_YAHOO | H20 | 635 | 663 | 663 | M1-A |
| ETHUSDT_SPOT | H5 | 635 | 663 | 663 | M1-A |
| ETHUSDT_SPOT | H20 | 635 | 663 | 663 | M1-A |
| GOLD_FUT_YAHOO | H5 | 635 | 663 | 663 | M1-A |
| GOLD_FUT_YAHOO | H20 | 635 | 663 | 663 | M1-A |
| IMOEX | H5 | 635 | 663 | 663 | M1-A |
| IMOEX | H20 | 635 | 663 | 663 | M1-A |
| NASDAQ100_INDEX | H5 | 635 | 663 | 663 | M1-A |
| NASDAQ100_INDEX | H20 | 635 | 663 | 663 | M1-A |
| RGBI | H5 | 635 | 663 | 663 | M1-A |
| RGBI | H20 | 635 | 663 | 663 | M1-A |
| SP500_INDEX | H5 | 635 | 663 | 663 | M1-A |
| SP500_INDEX | H20 | 635 | 663 | 663 | M1-A |

### 2024_onward

| Instrument | Horizon | M1-A | M1-B-K2 | M1-B-K3 | Lowest branch |
|---|---:|---:|---:|---:|---|
| BRENT_FUT_YAHOO | H5 | 675 | 672 | 672 | M1-B-K2 |
| BRENT_FUT_YAHOO | H20 | 658 | 655 | 655 | M1-B-K2 |
| BTCUSDT_SPOT | H5 | 682 | 679 | 679 | M1-B-K2 |
| BTCUSDT_SPOT | H20 | 682 | 679 | 679 | M1-B-K2 |
| CNYRUB_TOM | H5 | 682 | 679 | 679 | M1-B-K2 |
| CNYRUB_TOM | H20 | 682 | 679 | 679 | M1-B-K2 |
| COPPER_FUT_YAHOO | H5 | 675 | 672 | 672 | M1-B-K2 |
| COPPER_FUT_YAHOO | H20 | 658 | 655 | 655 | M1-B-K2 |
| ETHUSDT_SPOT | H5 | 682 | 679 | 679 | M1-B-K2 |
| ETHUSDT_SPOT | H20 | 682 | 679 | 679 | M1-B-K2 |
| GOLD_FUT_YAHOO | H5 | 675 | 672 | 672 | M1-B-K2 |
| GOLD_FUT_YAHOO | H20 | 658 | 655 | 655 | M1-B-K2 |
| IMOEX | H5 | 682 | 679 | 679 | M1-B-K2 |
| IMOEX | H20 | 682 | 679 | 679 | M1-B-K2 |
| NASDAQ100_INDEX | H5 | 682 | 679 | 679 | M1-B-K2 |
| NASDAQ100_INDEX | H20 | 682 | 679 | 679 | M1-B-K2 |
| RGBI | H5 | 676 | 673 | 673 | M1-B-K2 |
| RGBI | H20 | 658 | 655 | 655 | M1-B-K2 |
| SP500_INDEX | H5 | 682 | 679 | 679 | M1-B-K2 |
| SP500_INDEX | H20 | 682 | 679 | 679 | M1-B-K2 |

## 3. Horizon attrition

For each period and branch, this compares H20 candidate availability with H5 for the same instrument. It is a coverage comparison, not a comparison of realized returns.

| Period | Branch | Median H5 | Median H20 | Median H20/H5 | Instruments where H20 < H5 |
|---|---|---:|---:|---:|---:|
| pre_2020 | M1-A | 494 | 494 | 100.0% | 1 / 10 |
| pre_2020 | M1-B-K2 | 484 | 484 | 100.0% | 1 / 10 |
| pre_2020 | M1-B-K3 | 484 | 484 | 100.0% | 1 / 10 |
| 2020_2021 | M1-A | 641 | 641 | 100.0% | 0 / 10 |
| 2020_2021 | M1-B-K2 | 680 | 680 | 100.0% | 0 / 10 |
| 2020_2021 | M1-B-K3 | 680 | 680 | 100.0% | 0 / 10 |
| 2022_2023 | M1-A | 635 | 635 | 100.0% | 0 / 10 |
| 2022_2023 | M1-B-K2 | 663 | 663 | 100.0% | 0 / 10 |
| 2022_2023 | M1-B-K3 | 663 | 663 | 100.0% | 0 / 10 |
| 2024_onward | M1-A | 682 | 682 | 100.0% | 4 / 10 |
| 2024_onward | M1-B-K2 | 679 | 679 | 100.0% | 4 / 10 |
| 2024_onward | M1-B-K3 | 679 | 679 | 100.0% | 4 / 10 |

## 4. Branch comparison

Difference is M1-B candidate count minus M1-A for the same period/instrument/horizon. Positive values mean more available candidate dates, not a better model.

| Period | Comparison | Median difference | B has more | Equal | B has fewer |
|---|---|---:|---:|---:|---:|
| pre_2020 | M1-B-K2 − M1-A | -10 | 0 | 0 | 20 |
| pre_2020 | M1-B-K3 − M1-A | -10 | 0 | 0 | 20 |
| 2020_2021 | M1-B-K2 − M1-A | 39 | 20 | 0 | 0 |
| 2020_2021 | M1-B-K3 − M1-A | 39 | 20 | 0 | 0 |
| 2022_2023 | M1-B-K2 − M1-A | 28 | 20 | 0 | 0 |
| 2022_2023 | M1-B-K3 − M1-A | 28 | 20 | 0 | 0 |
| 2024_onward | M1-B-K2 − M1-A | -3 | 0 | 0 | 20 |
| 2024_onward | M1-B-K3 − M1-A | -3 | 0 | 0 | 20 |

## 5. Decision-useful observations

### pre_2020
- Sum across branch/instrument/horizon cells (overlapping dates; not a unique-observation total): 29,156.
- Lowest median-availability instrument/horizon pairs across branches:
  - COPPER_FUT_YAHOO H20: median 463.
  - COPPER_FUT_YAHOO H5: median 477.
  - BRENT_FUT_YAHOO H5: median 484.
- Highest median-availability instrument/horizon pairs across branches:
  - BRENT_FUT_YAHOO H5: median 484.
  - BRENT_FUT_YAHOO H20: median 484.
  - BTCUSDT_SPOT H5: median 484.

### 2020_2021
- Sum across branch/instrument/horizon cells (overlapping dates; not a unique-observation total): 40,020.
- Lowest median-availability instrument/horizon pairs across branches:
  - BRENT_FUT_YAHOO H5: median 680.
  - BRENT_FUT_YAHOO H20: median 680.
  - BTCUSDT_SPOT H5: median 680.
- Highest median-availability instrument/horizon pairs across branches:
  - BRENT_FUT_YAHOO H5: median 680.
  - BRENT_FUT_YAHOO H20: median 680.
  - BTCUSDT_SPOT H5: median 680.

### 2022_2023
- Sum across branch/instrument/horizon cells (overlapping dates; not a unique-observation total): 39,220.
- Lowest median-availability instrument/horizon pairs across branches:
  - BRENT_FUT_YAHOO H5: median 663.
  - BRENT_FUT_YAHOO H20: median 663.
  - BTCUSDT_SPOT H5: median 663.
- Highest median-availability instrument/horizon pairs across branches:
  - BRENT_FUT_YAHOO H5: median 663.
  - BRENT_FUT_YAHOO H20: median 663.
  - BTCUSDT_SPOT H5: median 663.

### 2024_onward
- Sum across branch/instrument/horizon cells (overlapping dates; not a unique-observation total): 40,431.
- Lowest median-availability instrument/horizon pairs across branches:
  - BRENT_FUT_YAHOO H20: median 655.
  - COPPER_FUT_YAHOO H20: median 655.
  - GOLD_FUT_YAHOO H20: median 655.
- Highest median-availability instrument/horizon pairs across branches:
  - BTCUSDT_SPOT H20: median 679.
  - BTCUSDT_SPOT H5: median 679.
  - CNYRUB_TOM H20: median 679.

## 6. What this audit does not decide

- It does not convert raw candidate observations into state-specific Kish ESS.
- It does not set period support minima automatically. A period minimum must be feasible for the weaker instrument/horizon profiles and must preserve the already-approved requirement that a profile be supported in at least two periods, with 2024 onward evaluated separately.
- It does not change the existing local profile stability rules or the Holm inference family.
- It does not rank M1-A versus M1-B on model quality. Availability is a data-coverage property only.
- No OOS posterior, state labels, conditional return profiles or survival verdicts are inspected or produced.
