# H6 EDA-States — stability survivors with intermediate Holm correction

## Scope and provenance

- Run UTC: 2026-12-22T01:13:03.306176+00:00
- EDA code commit: 089f3d01a3136fab8edae724145f0a0a616b8c12
- Decision rows: 13484
- Monthly expanding folds: 443
- Stability filter: the eight target cells that passed all four registered stability gates.
- Multiplicity family for this intermediate check: all 40 registered EDA-States joint hypotheses.
- Procedure: Holm step-down, family-wise error rate 5%.
- Report scope: only the eight stability survivors are displayed; Holm ranks and adjusted p-values were computed using all 40 EDA tests.
- This is an intermediate EDA-only correction, not the final prospective 140-hypothesis correction.

## Results

| Instrument | Horizon | K | Raw p-value | Holm-adjusted p (EDA-40) | Holm reject at 5% | Stability gates |
|---|---:|---:|---:|---:|---|---|
| NASDAQ100_INDEX | H20 | K2 | 1.83574328e-07 | 6.608675807e-06 | PASS | PASS |
| NASDAQ100_INDEX | H5 | K3 | 2.365344647e-07 | 8.278706266e-06 | PASS | PASS |
| GOLD_FUT_YAHOO | H20 | K2 | 2.635914232e-06 | 8.698516964e-05 | PASS | PASS |
| SP500_INDEX | H20 | K2 | 8.153842133e-05 | 0.002119998955 | PASS | PASS |
| BRENT_FUT_YAHOO | H5 | K2 | 0.01011568391 | 0.1618509426 | FAIL | PASS |
| GOLD_FUT_YAHOO | H5 | K3 | 0.03073805828 | 0.3319817184 | FAIL | PASS |
| GOLD_FUT_YAHOO | H5 | K2 | 0.04470027832 | 0.3576022266 | FAIL | PASS |
| COPPER_FUT_YAHOO | H5 | K2 | 0.7337059751 | 1 | FAIL | PASS |

## Decision summary

- Stability survivors: 8 / 40.
- Survivors also passing intermediate Holm(40): 4 / 8.
- Survivors failing intermediate Holm(40): 4 / 8.
- A cell is retained as statistically supported at this stage only if it passes both its stability gates and Holm-adjusted p < 0.05 in the EDA-40 family.
- Holm failure does not erase the stability result; it means the cell does not meet the intermediate family-wise significance criterion.

## Interpretation limits

- The correction covers all 40 EDA-States hypotheses, including the 32 cells not shown in this survivor-only table. Correcting only the selected eight would ignore the 40-cell selection process and be anti-conservative.
- The registered prospective family remains 140 hypotheses: EDA-States 40, HMM-A 40, HMM-B 40 and M3 20. This report does not replace the final Holm correction over all 140.
- The report does not establish causality, trading utility, or incremental value over existing volatility/VaR outputs.
- Stability and statistical significance are separate gates; both are reported.

## Source artifacts

- target_cell_inference.csv
- target_cell_stability.csv
- run_metadata.json
