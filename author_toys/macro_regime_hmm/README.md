# AUTHOR TOY 2 — Macro Regime Discovery (HMM)

> AUTHOR TOY / NON-RESEARCH / NON-PRODUCTION. Exploratory learning experiment only. Not part of Global Macro Research, Stage 2, the approved hypothesis pool, Selector, portfolio, or production pipeline.

## Question

Do four-market macro observations support persistent latent states beyond one Gaussian state, and do intermarket features add useful structure? This is state discovery, not directional forecasting or a trading signal.

## Universe

- IMOEX, CNY/RUB, RGBI: traded assets for ex-post characterization.
- Brent: macro marker only. It is not treated as a tradable asset or included in forward-return summaries.

## Features

Two feature sets:

1. CORE_16: momentum 5/20 and volatility 20/60 for each of four instruments.
2. INTERMARKET_31: CORE_16 + 20/60 rolling correlations for all six pairs + three 20-observation relative-momentum differences (Brent-CNY/RUB, Brent-IMOEX, CNY/RUB-IMOEX).

All features use observations strictly before the decision date. Correlations use only exact shared return intervals with identical start and end dates. Complete-case rows only; no forward fill or synthetic values. Latest observation must be no more than three calendar days old. Features crossing a continuity break are invalid.

## Model

- Custom Gaussian HMM with diagonal emission covariance and Baum-Welch EM.
- K=1,2,3,4. K=1 is the no-switching single-Gaussian baseline. Without K=1, the question "do states exist?" cannot be tested.
- Five fixed initializations for K=2/3/4.
- Diagnostics: train BIC within each feature set, held-out mean predictive log score, occupancy/duration, and seed stability (adjusted Rand index).
- BIC and held-out log scores are compared only within the same feature set. Neither score is directly comparable across CORE_16 and INTERMARKET_31 because the observed feature dimensions differ. Across feature sets, compare state occupancy, transition structure, stability, and ex-post traded-asset characterization descriptively; do not claim a formal incremental predictive gain.

## Leakage controls

Chronological 70/30 split. StandardScaler is fitted on train only. HMM parameters are fitted on train only and frozen on test. Test probabilities are causal forward-filtered P(S_t | X_1,...,X_t). No smoothing and no full-sample Viterbi decoding.

Forward H5/H20 returns for IMOEX, CNY/RUB and RGBI are ex-post descriptions only. They are not features, fitting targets, or selection criteria. Brent is excluded from traded-asset outcomes.

## Run

From repository root:

\`\`\`powershell
python -m unittest author_toys.macro_regime_hmm.test_macro_regime_hmm -v
python -m author_toys.macro_regime_hmm.macro_regime_hmm
\`\`\`

Dependencies: numpy, pandas, scipy, scikit-learn. The runner reads the existing processed and decision-panel SQLite databases in read-only mode and validates their lineage.

## Outputs

Local only, under author_toys/macro_regime_hmm/output/:

- model_comparison.csv
- state_profiles.csv
- transition_matrices.csv
- test_filtered_probabilities.csv
- traded_asset_state_characterization.csv
- seed_stability.csv
- run_metadata.json

Markdown report: author_toys/macro_regime_hmm/RESULTS.md. Generated output is ignored by git.

## Interpretation rules

A model with K>1 will partition observations by construction. Evidence for useful discrete states requires K>1 to improve held-out log score versus K=1, supportive BIC within the same feature set, non-degenerate occupancy, stable assignments across seeds, and interpretable profiles.

Overlapping momentum, volatility and correlation windows are persistent by construction. An HMM may learn mechanical persistence rather than genuine economic regimes. Duration alone is not proof. No p-values, portfolio metrics, transaction costs, strategy returns, or production claims are produced.
