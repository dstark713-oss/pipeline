# Three-hypothesis research pass — 2026-12-09

- Generated UTC: 2026-12-09T18:27:23.144169+00:00
- One invocation. Read-only Parquet/SQLite inputs. NumPy vectorization and matrix least-squares; no compiled loop justified.

## H4 — Ridge H20 volatility overlay

- Folds: final_lockbox, wf1, wf2, wf3, wf4.
- Lockbox: final_lockbox explicitly included and consumed; it is no longer an untouched holdout
- SBMM residual-cash carry available: False; valid H20 coverage: 0.0%.
- Remove Ridge TOP10 names in the highest 20% realized-volatility rank of the date's PIT TOP50. Cash filter retains original 10% weights; full filter renormalizes survivors.

| Fold | Dates | Non-overlap H20 | Baseline mean | Cash-filter mean | Full-filter mean | Exposure | Base Sharpe | Cash Sharpe | Full Sharpe | Baseline MDD | Cash MDD | Full MDD | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
- H4 overall gate: **INCONCLUSIVE**.
| final_lockbox | 530 | 27 | -0.681% | -0.602% | -0.673% | 90.6% | -0.286 | -0.280 | -0.239 | -37.0% | -33.8% | -35.1% | PASS |
| wf1 | 549 | 28 | 2.190% | 1.628% | 2.238% | 71.3% | 1.281 | 1.651 | 1.619 | -22.2% | -7.6% | -11.3% | PASS |
| wf2 | 550 | 28 | 1.403% | 1.315% | 1.594% | 82.6% | 0.781 | 0.638 | 0.740 | -13.3% | -12.5% | -13.8% | INCONCLUSIVE |
| wf3 | 395 | 20 | 2.320% | 1.299% | 1.829% | 73.7% | 2.094 | 1.567 | 1.769 | -9.2% | -8.8% | -10.9% | INCONCLUSIVE |
| wf4 | 410 | 21 | 1.111% | 0.780% | 1.094% | 79.7% | 0.341 | 0.622 | 0.591 | -27.6% | -20.2% | -24.4% | PASS |
- final_lockbox cash-minus-baseline: 0.078%; HAC CI [-0.345%, 0.502%], block bootstrap [-0.356%, 0.462%].
- wf1 cash-minus-baseline: -0.562%; HAC CI [-1.412%, 0.288%], block bootstrap [-1.428%, 0.245%].
- wf2 cash-minus-baseline: -0.088%; HAC CI [-0.493%, 0.318%], block bootstrap [-0.496%, 0.319%].
- wf3 cash-minus-baseline: -1.021%; HAC CI [-1.580%, -0.462%], block bootstrap [-1.599%, -0.478%].
- wf4 cash-minus-baseline: -0.331%; HAC CI [-1.790%, 1.129%], block bootstrap [-1.935%, 0.979%].

## H5 — Global macro stress state

VIX 5-observation return AND US10Y 5-observation yield change above their expanding prior-only 80th percentiles; 252-observation warm-up; continuity-safe lags; <=4-day feature age.

| Market | H | N stress | N control | Mean stress | Mean control | Difference | HAC CI | Bootstrap CI | Holm p | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| SP500_INDEX | 1 | 480 | 10535 | -0.000% | 0.035% | -0.035% | [-0.281%, 0.211%] | [-0.279%, 0.213%] | 1.0000 | REJECT |
| SP500_INDEX | 5 | 480 | 10533 | 0.220% | 0.169% | 0.051% | [-0.329%, 0.431%] | [-0.326%, 0.421%] | 1.0000 | INCONCLUSIVE |
| SP500_INDEX | 20 | 478 | 10514 | 1.081% | 0.754% | 0.327% | [-0.294%, 0.947%] | [-0.294%, 0.943%] | 1.0000 | INCONCLUSIVE |
| NASDAQ100_INDEX | 1 | 480 | 10535 | 0.052% | 0.053% | -0.000% | [-0.291%, 0.290%] | [-0.270%, 0.300%] | 1.0000 | REJECT |
| NASDAQ100_INDEX | 5 | 480 | 10533 | 0.464% | 0.264% | 0.201% | [-0.274%, 0.676%] | [-0.245%, 0.661%] | 1.0000 | INCONCLUSIVE |
| NASDAQ100_INDEX | 20 | 478 | 10514 | 1.856% | 1.238% | 0.618% | [-0.285%, 1.521%] | [-0.214%, 1.498%] | 1.0000 | INCONCLUSIVE |
| BTCUSDT_SPOT | 1 | 183 | 3603 | -0.134% | 0.185% | -0.319% | [-0.912%, 0.274%] | [-0.927%, 0.279%] | 1.0000 | REJECT |
| BTCUSDT_SPOT | 5 | 183 | 3603 | 0.687% | 0.926% | -0.240% | [-2.288%, 1.808%] | [-2.338%, 1.830%] | 1.0000 | REJECT |
| BTCUSDT_SPOT | 20 | 181 | 3591 | 4.622% | 3.825% | 0.796% | [-3.598%, 5.191%] | [-3.595%, 5.220%] | 1.0000 | INCONCLUSIVE |
| ETHUSDT_SPOT | 1 | 156 | 2646 | -0.315% | 0.166% | -0.481% | [-1.255%, 0.292%] | [-1.243%, 0.292%] | 1.0000 | REJECT |
| ETHUSDT_SPOT | 5 | 156 | 2646 | -0.380% | 0.767% | -1.147% | [-3.592%, 1.298%] | [-3.779%, 1.335%] | 1.0000 | REJECT |
| ETHUSDT_SPOT | 20 | 154 | 2634 | 2.147% | 3.139% | -0.992% | [-6.416%, 4.433%] | [-6.210%, 4.393%] | 1.0000 | REJECT |
| IMOEX | 1 | 326 | 8494 | 0.104% | 0.117% | -0.014% | [-0.387%, 0.360%] | [-0.394%, 0.356%] | 1.0000 | REJECT |
| IMOEX | 5 | 313 | 8264 | 0.024% | 0.315% | -0.291% | [-1.458%, 0.876%] | [-1.413%, 0.900%] | 1.0000 | REJECT |
| IMOEX | 20 | 265 | 7560 | 1.773% | 1.316% | 0.457% | [-2.207%, 3.121%] | [-2.274%, 3.302%] | 1.0000 | INCONCLUSIVE |
| RGBI | 1 | 268 | 6874 | -0.103% | -0.030% | -0.073% | [-0.219%, 0.073%] | [-0.204%, 0.091%] | 1.0000 | REJECT |
| RGBI | 5 | 253 | 6521 | -0.132% | -0.002% | -0.130% | [-0.628%, 0.368%] | [-0.614%, 0.392%] | 1.0000 | REJECT |
| RGBI | 20 | 205 | 5830 | -0.031% | 0.064% | -0.095% | [-0.761%, 0.571%] | [-0.734%, 0.563%] | 1.0000 | REJECT |
| CNYRUB_TOM | 1 | 199 | 4025 | 0.103% | -0.011% | 0.113% | [-0.169%, 0.396%] | [-0.174%, 0.414%] | 1.0000 | INCONCLUSIVE |
| CNYRUB_TOM | 5 | 196 | 4004 | 0.178% | 0.073% | 0.105% | [-0.592%, 0.803%] | [-0.573%, 0.776%] | 1.0000 | INCONCLUSIVE |
| CNYRUB_TOM | 20 | 167 | 3866 | -0.292% | 0.835% | -1.127% | [-2.422%, 0.169%] | [-2.460%, 0.121%] | 1.0000 | REJECT |

## H6 — BTC/ETH lead-lag

Expanding OLS: baseline own-market lag1 + VIX lag1 + US10Y lag1; extended adds BTC/ETH lags 1-3. Train-only standardization; first 50% initial history, then four chronological test blocks; purge training labels by their actual target-end close date before each test block.

| Target | H | OOS N | Folds | RMSE base | RMSE extended | Δ OOS R² | MSE improvement | HAC CI | Bootstrap CI | Holm p | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SP500_INDEX | 1 | 1596 | 4 | 0.01056 | 0.01057 | -0.00136 | -0.00000014 | [-0.00000207, 0.00000178] | [-0.00000198, 0.00000192] | 1.0000 | REJECT |
| SP500_INDEX | 5 | 1592 | 4 | 0.02262 | 0.02267 | -0.00487 | -0.00000248 | [-0.00001070, 0.00000574] | [-0.00001032, 0.00000613] | 1.0000 | REJECT |
| NASDAQ100_INDEX | 1 | 1596 | 4 | 0.01424 | 0.01426 | -0.00332 | -0.00000066 | [-0.00000320, 0.00000189] | [-0.00000313, 0.00000201] | 1.0000 | REJECT |
| NASDAQ100_INDEX | 5 | 1592 | 4 | 0.03020 | 0.03023 | -0.00235 | -0.00000215 | [-0.00001104, 0.00000675] | [-0.00001076, 0.00000700] | 1.0000 | REJECT |
| BTCUSDT_SPOT | 1 | 1596 | 4 | 0.02554 | 0.02562 | -0.00661 | -0.00000430 | [-0.00001100, 0.00000239] | [-0.00001123, 0.00000230] | 1.0000 | REJECT |
| BTCUSDT_SPOT | 5 | 1594 | 4 | 0.05792 | 0.05793 | -0.00029 | -0.00000096 | [-0.00003097, 0.00002905] | [-0.00003184, 0.00002885] | 1.0000 | REJECT |
| ETHUSDT_SPOT | 1 | 1596 | 4 | 0.03522 | 0.03519 | 0.00157 | 0.00000194 | [-0.00000677, 0.00001065] | [-0.00000610, 0.00001120] | 1.0000 | INCONCLUSIVE |
| ETHUSDT_SPOT | 5 | 1594 | 4 | 0.07974 | 0.08004 | -0.00775 | -0.00004841 | [-0.00015010, 0.00005327] | [-0.00015532, 0.00004752] | 1.0000 | REJECT |
| IMOEX | 1 | 1549 | 4 | 0.01453 | 0.01458 | -0.00634 | -0.00000132 | [-0.00000336, 0.00000071] | [-0.00000339, 0.00000080] | 1.0000 | REJECT |
| IMOEX | 5 | 1520 | 4 | 0.03310 | 0.03323 | -0.00837 | -0.00000904 | [-0.00002516, 0.00000708] | [-0.00002516, 0.00000670] | 1.0000 | REJECT |
| RGBI | 1 | 1516 | 4 | 0.00454 | 0.00456 | -0.00637 | -0.00000013 | [-0.00000035, 0.00000009] | [-0.00000038, 0.00000005] | 1.0000 | REJECT |
| RGBI | 5 | 1461 | 4 | 0.01844 | 0.01844 | 0.00062 | 0.00000020 | [-0.00000189, 0.00000229] | [-0.00000146, 0.00000278] | 1.0000 | INCONCLUSIVE |
| CNYRUB_TOM | 1 | 1576 | 4 | 0.01171 | 0.01172 | -0.00172 | -0.00000024 | [-0.00000096, 0.00000049] | [-0.00000100, 0.00000049] | 1.0000 | REJECT |
| CNYRUB_TOM | 5 | 1560 | 4 | 0.02596 | 0.02596 | -0.00015 | -0.00000010 | [-0.00000323, 0.00000303] | [-0.00000340, 0.00000290] | 1.0000 | REJECT |

## Limitations

- final_lockbox included by explicit user instruction and consumed; no longer an untouched holdout.
- Macro decision timing is date-based at 00:05 UTC, not verified intraday publication-time certification.
- Forward horizons count usable observations, not certified exchange sessions.
- No transaction costs, slippage, market impact or executable futures roll model.
- H4 residual cash uses the SBMM adjusted-close H20 return when available; if SBMM history is absent, residual cash is marked at zero and the report flags the lower-bound approximation.
- No allocation or trade is generated.

## Reproduction

    python -m unittest scripts.portfolio.test_three_hypotheses -v
    python scripts/portfolio/run_three_hypotheses.py

Machine-readable output: data/portfolio_research/three_hypotheses_2026-12-09.json (Git-ignored).
