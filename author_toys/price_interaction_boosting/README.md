# AUTHOR TOY — Price Interaction Boosting

> **AUTHOR TOY / NON-RESEARCH / NON-PRODUCTION.**
> This folder is an author's exploratory playground. It is not part of Global Macro Research, Stage 2, the approved hypothesis pool, any H-module, Selector, portfolio or production pipeline. It must not be used as evidence for or against any registered research hypothesis.

## Question

Can a small gradient-boosting model extract useful OOS information from lagged returns of four markets, and does allowing depth-2 conditional splits help over a model restricted to additive one-feature splits?

## Universe and targets

Four separate target runs:
- IMOEX
- Brent (\`BRENT_FUT_YAHOO\`)
- CNY/RUB (\`CNYRUB_TOM\`)
- RGBI

Each target is modelled independently at H1, H5 and H20 usable observations. Features for every run contain the one-observation log-return lags 1, 2, 3, 5 and 10 and 20 for all four instruments. No correlation, pair, interaction or macro relationship is prescribed in advance.

Features use only closes strictly before the decision date. Each instrument must have a fresh previous observation no older than three calendar days. Lag returns crossing a continuity-segment break are invalid. The target starts after the decision date and ends at the H-th usable close.

## Model comparison

Three fixed small GradientBoostingRegressor variants per target/horizon:

1. \`OWN_ONLY_DEPTH2\`: only the target instrument's lags; tree depth 2.
2. \`ALL_ASSETS_ADDITIVE_DEPTH1\`: all 24 lags; depth 1 stumps. An ensemble of one-feature splits cannot express feature-feature conditional interactions.
3. \`ALL_ASSETS_INTERACTION_DEPTH2\`: all 24 lags; depth 2. A child split can condition on the parent split, allowing simple pairwise nonlinear interactions.

Fixed parameters: 80 estimators, learning rate 0.03, min leaf 30, subsample 0.8, Huber loss, seed 29. No hyperparameter search.

A chronological 70/30 split is used for each target/horizon. Training labels whose target endpoint reaches or crosses the test boundary are purged. The test period is a single holdout, so results are exploratory and not a robust research-grade OOS validation.

## Run

From repository root:

\`\`\`powershell
python -m unittest author_toys.price_interaction_boosting.test_price_interaction_toy -v
python -m author_toys.price_interaction_boosting.price_interaction_toy
\`\`\`

The runner reads the existing processed and decision-panel SQLite databases in read-only mode. It checks their processing version and source-inventory fingerprint match. It does not write to either database.

## Outputs

Local only, under \`author_toys/price_interaction_boosting/output/\`:
- \`oos_metrics.csv\`
- \`feature_importance.csv\`
- \`interaction_diagnostics.json\`
- \`oos_predictions.csv\`
- \`run_metadata.json\`

The Markdown report is written to \`author_toys/price_interaction_boosting/RESULTS.md\`.

Do not commit generated outputs or database files.

## Reading the results

- Compare \`ALL_ASSETS_ADDITIVE_DEPTH1\` with \`OWN_ONLY_DEPTH2\` to see whether other markets add predictive information in this toy.
- Compare \`ALL_ASSETS_INTERACTION_DEPTH2\` with \`ALL_ASSETS_ADDITIVE_DEPTH1\` to see whether permitting conditional nonlinear splits helps on the holdout.
- Feature importance is an internal split-utility ranking, not inference or causality.
- Cross-instrument two-split paths show that a tree conditions a child split on a parent split from another instrument. This is a structural diagnostic, not proof of a stable economic interaction.
- No p-values, portfolio metrics, transaction costs, strategy returns, or claims of tradability are produced.

The only intended conclusion is whether this particular small model appears able to exploit cross-market lag structure in this one exploratory holdout.
