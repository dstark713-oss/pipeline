# AUTHOR TOY 2 — Macro Regime Discovery (HMM)

> NON-RESEARCH / NON-PRODUCTION. Exploratory state discovery only; not part of Global Macro Research, Stage 2, Selector, portfolio, or production.

## Question

Do observations support persistent latent states beyond one Gaussian state, and do intermarket features add useful structure?

## Fixed design

- IMOEX, CNY/RUB, RGBI are traded assets for ex-post characterization; Brent is a macro marker only.
- CORE: 16 features: momentum 5/20 and volatility 20/60 for each market.
- INTERMARKET: 31 features: CORE + correlations 20/60 for all six pairs + three relative momentum differences.
- Correlations use exact shared return intervals; all features are prior-only and complete-case.
- Gaussian HMM, diagonal emissions, Baum-Welch EM; five initializations for K=2/3/4.
- K=1 is the no-switching baseline. K>1 must beat it; otherwise no evidence for discrete states.
- Chronological 70/30; scaler/model fit on train only; frozen parameters and causal forward filter on test.
- Test begins: 2022-09-23 00:00:00. No smoothing or full-sample Viterbi decoding.

## Coverage

- Complete rows: 3893
- Rejections: {"stale_or_missing": 8717, "insufficient_history_or_continuity": 874, "incomplete_exact_interval_features": 0}

## Model comparison

| Features | K | Train BIC | Test mean log score | Seed ARI | Converged |
|---|---:|---:|---:|---:|---|
| CORE_16 | 1 | 123984.57 | -18.57664 | 1.000 | True |
| CORE_16 | 2 | 70006.68 | -17.07463 | 1.000 | True |
| CORE_16 | 3 | 58747.13 | -15.77850 | 0.673 | True |
| CORE_16 | 4 | 62906.58 | -15.30366 | 0.990 | True |
| INTERMARKET_31 | 1 | 240220.10 | -41.82004 | 1.000 | True |
| INTERMARKET_31 | 2 | 179664.24 | -40.66862 | 1.000 | True |
| INTERMARKET_31 | 3 | 168216.25 | -36.87371 | 0.435 | True |
| INTERMARKET_31 | 4 | 163009.22 | -36.73202 | 0.670 | True |

BIC and test log scores are compared only within each feature set; neither is directly comparable across CORE and INTERMARKET because dimensions differ. Across feature sets, inspect occupancy, transitions, stability and ex-post outcome profiles descriptively.

## State occupancy

| Features | Split | State | N | Occupancy | Mean posterior | Expected duration (obs) |
|---|---|---:|---:|---:|---:|---:|
| CORE_16 | train | 0 | 2725 | 1.000 | 1.000 | 1000000000.0 |
| CORE_16 | test | 0 | 1168 | 1.000 | 1.000 | 1000000000.0 |
| CORE_16 | train | 0 | 2136 | 0.784 | 0.784 | 300.4 |
| CORE_16 | train | 1 | 589 | 0.216 | 0.216 | 81.1 |
| CORE_16 | test | 0 | 721 | 0.617 | 0.617 | 300.4 |
| CORE_16 | test | 1 | 447 | 0.383 | 0.383 | 81.1 |
| CORE_16 | train | 0 | 1284 | 0.471 | 0.472 | 121.1 |
| CORE_16 | train | 1 | 434 | 0.159 | 0.159 | 142.0 |
| CORE_16 | train | 2 | 1007 | 0.370 | 0.369 | 68.8 |
| CORE_16 | test | 0 | 266 | 0.228 | 0.230 | 121.1 |
| CORE_16 | test | 1 | 184 | 0.158 | 0.158 | 142.0 |
| CORE_16 | test | 2 | 718 | 0.615 | 0.612 | 68.8 |
| CORE_16 | train | 0 | 519 | 0.190 | 0.191 | 47.2 |
| CORE_16 | train | 1 | 2020 | 0.741 | 0.741 | 288.0 |
| CORE_16 | train | 2 | 29 | 0.011 | 0.011 | 28.9 |
| CORE_16 | train | 3 | 157 | 0.058 | 0.058 | 39.4 |
| CORE_16 | test | 0 | 478 | 0.409 | 0.410 | 47.2 |
| CORE_16 | test | 1 | 627 | 0.537 | 0.537 | 288.0 |
| CORE_16 | test | 2 | 0 | 0.000 | 0.000 | 28.9 |
| CORE_16 | test | 3 | 63 | 0.054 | 0.053 | 39.4 |
| INTERMARKET_31 | train | 0 | 2725 | 1.000 | 1.000 | 1000000000.0 |
| INTERMARKET_31 | test | 0 | 1168 | 1.000 | 1.000 | 1000000000.0 |
| INTERMARKET_31 | train | 0 | 2166 | 0.795 | 0.794 | 305.5 |
| INTERMARKET_31 | train | 1 | 559 | 0.205 | 0.206 | 77.9 |
| INTERMARKET_31 | test | 0 | 721 | 0.617 | 0.617 | 305.5 |
| INTERMARKET_31 | test | 1 | 447 | 0.383 | 0.383 | 77.9 |
| INTERMARKET_31 | train | 0 | 281 | 0.103 | 0.104 | 69.8 |
| INTERMARKET_31 | train | 1 | 698 | 0.256 | 0.255 | 55.5 |
| INTERMARKET_31 | train | 2 | 1746 | 0.641 | 0.641 | 211.1 |
| INTERMARKET_31 | test | 0 | 79 | 0.068 | 0.068 | 69.8 |
| INTERMARKET_31 | test | 1 | 642 | 0.550 | 0.550 | 55.5 |
| INTERMARKET_31 | test | 2 | 447 | 0.383 | 0.383 | 211.1 |
| INTERMARKET_31 | train | 0 | 450 | 0.165 | 0.165 | 74.3 |
| INTERMARKET_31 | train | 1 | 927 | 0.340 | 0.340 | 84.0 |
| INTERMARKET_31 | train | 2 | 1166 | 0.428 | 0.428 | 104.2 |
| INTERMARKET_31 | train | 3 | 182 | 0.067 | 0.067 | 45.7 |
| INTERMARKET_31 | test | 0 | 519 | 0.444 | 0.444 | 74.3 |
| INTERMARKET_31 | test | 1 | 63 | 0.054 | 0.054 | 84.0 |
| INTERMARKET_31 | test | 2 | 586 | 0.502 | 0.502 | 104.2 |
| INTERMARKET_31 | test | 3 | 0 | 0.000 | 0.000 | 45.7 |

## Ex-post traded-asset characterization

Forward H5/H20 returns are not model inputs or fitting targets. Brent is excluded.

| K | Asset | H | State | N | Mean | Median | Std |
|---:|---|---:|---:|---:|---:|---:|---:|
| 2 | CNYRUB | H5 | 0 | 721 | 0.00172 | 0.00047 | 0.02020 |
| 2 | CNYRUB | H5 | 1 | 447 | 0.00066 | 0.00148 | 0.02509 |
| 2 | CNYRUB | H20 | 0 | 721 | 0.00866 | 0.00945 | 0.03733 |
| 2 | CNYRUB | H20 | 1 | 447 | -0.00291 | -0.01186 | 0.05762 |
| 2 | IMOEX | H5 | 0 | 721 | 0.00293 | 0.00472 | 0.02254 |
| 2 | IMOEX | H5 | 1 | 447 | -0.00040 | -0.00133 | 0.03612 |
| 2 | IMOEX | H20 | 0 | 721 | 0.01147 | 0.01613 | 0.04807 |
| 2 | IMOEX | H20 | 1 | 447 | 0.00156 | -0.00803 | 0.06644 |
| 2 | RGBI | H5 | 0 | 721 | -0.00189 | -0.00224 | 0.00971 |
| 2 | RGBI | H5 | 1 | 439 | 0.00074 | -0.00008 | 0.01407 |
| 2 | RGBI | H20 | 0 | 721 | -0.00729 | -0.00856 | 0.01915 |
| 2 | RGBI | H20 | 1 | 419 | 0.00485 | 0.00139 | 0.02812 |
| 3 | CNYRUB | H5 | 0 | 79 | -0.00366 | -0.00532 | 0.02460 |
| 3 | CNYRUB | H5 | 1 | 642 | -0.00013 | -0.00011 | 0.02335 |
| 3 | CNYRUB | H5 | 2 | 447 | 0.00426 | 0.00465 | 0.01957 |
| 3 | CNYRUB | H20 | 0 | 79 | -0.03642 | -0.03309 | 0.04016 |
| 3 | CNYRUB | H20 | 1 | 642 | 0.00393 | -0.00192 | 0.04957 |
| 3 | CNYRUB | H20 | 2 | 447 | 0.01184 | 0.01298 | 0.03856 |
| 3 | IMOEX | H5 | 0 | 79 | 0.00500 | 0.00076 | 0.03076 |
| 3 | IMOEX | H5 | 1 | 642 | -0.00281 | -0.00223 | 0.03255 |
| 3 | IMOEX | H5 | 2 | 447 | 0.00748 | 0.00974 | 0.01946 |
| 3 | IMOEX | H20 | 0 | 79 | 0.03993 | 0.05395 | 0.06302 |
| 3 | IMOEX | H20 | 1 | 642 | -0.00729 | -0.00831 | 0.05893 |
| 3 | IMOEX | H20 | 2 | 447 | 0.02349 | 0.02393 | 0.04196 |
| 3 | RGBI | H5 | 0 | 79 | -0.00034 | -0.00176 | 0.00876 |
| 3 | RGBI | H5 | 1 | 634 | -0.00017 | -0.00092 | 0.01382 |
| 3 | RGBI | H5 | 2 | 447 | -0.00202 | -0.00211 | 0.00802 |
| 3 | RGBI | H20 | 0 | 70 | -0.00154 | 0.00271 | 0.01989 |
| 3 | RGBI | H20 | 1 | 623 | 0.00161 | -0.00165 | 0.02595 |
| 3 | RGBI | H20 | 2 | 447 | -0.00920 | -0.00914 | 0.01877 |
| 4 | CNYRUB | H5 | 0 | 519 | 0.00126 | 0.00166 | 0.02443 |
| 4 | CNYRUB | H5 | 1 | 63 | -0.00513 | -0.00990 | 0.02371 |
| 4 | CNYRUB | H5 | 2 | 586 | 0.00206 | 0.00102 | 0.01974 |
| 4 | CNYRUB | H20 | 0 | 519 | 0.00658 | 0.00071 | 0.05353 |
| 4 | CNYRUB | H20 | 1 | 63 | -0.04220 | -0.04309 | 0.02744 |
| 4 | CNYRUB | H20 | 2 | 586 | 0.00714 | 0.00777 | 0.03803 |
| 4 | IMOEX | H5 | 0 | 519 | 0.00027 | -0.00133 | 0.03564 |
| 4 | IMOEX | H5 | 1 | 63 | -0.00632 | -0.00243 | 0.01660 |
| 4 | IMOEX | H5 | 2 | 586 | 0.00374 | 0.00646 | 0.02141 |
| 4 | IMOEX | H20 | 0 | 519 | 0.00139 | -0.00377 | 0.06790 |
| 4 | IMOEX | H20 | 1 | 63 | -0.02737 | -0.03328 | 0.02691 |
| 4 | IMOEX | H20 | 2 | 586 | 0.01702 | 0.01884 | 0.04292 |
| 4 | RGBI | H5 | 0 | 519 | 0.00134 | 0.00031 | 0.01412 |
| 4 | RGBI | H5 | 1 | 55 | 0.00204 | -0.00084 | 0.00632 |
| 4 | RGBI | H5 | 2 | 586 | -0.00315 | -0.00287 | 0.00877 |
| 4 | RGBI | H20 | 0 | 519 | 0.00411 | 0.00050 | 0.02784 |
| 4 | RGBI | H20 | 1 | 35 | 0.00222 | 0.00325 | 0.00556 |
| 4 | RGBI | H20 | 2 | 586 | -0.00927 | -0.00971 | 0.01758 |

## Interpretation limits

- A model with K>1 will partition data by construction; that alone does not establish natural macro regimes.
- Overlapping rolling features can create persistence mechanically; duration alone is not proof of regimes.
- Diagonal covariance assumes conditional independence within state; chosen to control parameter count.
- Useful states require better held-out log score than K=1, supportive within-set BIC, non-degenerate occupancy, seed stability, and interpretable profiles.
- Forward returns are descriptive only. No strategy, signal, causality, or production integration is tested.
