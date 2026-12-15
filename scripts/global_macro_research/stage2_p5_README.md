# Stage 2 / Batch 5 — P5 Pairwise Dependence Persistence

Frozen scope: [stage2_p5_frozen_design.md](../../docs/research/global_macro_trading/designs/stage2_p5_frozen_design.md).

P5 asks one question: does the correlation over the previous 60 exact common return intervals contain statistically significant information about the correlation over the next 20 exact common return intervals?

The implementation is statistical only. It does not evaluate trading, portfolio outcomes, money, or Selector utility.

## 1. Run the unit tests

From repository root:

```powershell
python -m unittest scripts.global_macro_research.tests.test_stage2_p5_pairwise_dependence scripts.global_macro_research.tests.test_stage2_p5_data_gate -v
```

## 2. Run the read-only Data Gate

```powershell
python -m scripts.global_macro_research.stage2_p5_data_gate
```

Inspect:

- `docs/research/global_macro_trading/reports/stage2_p5_data_gate.md`
- `data/gm_dataset/stage2_batch5/stage2_p5_data_gate.json`

The gate checks:
- processed database / decision panel lineage;
- all nine canonical instrument IDs required by the seven fixed pairs;
- usable observations and non-empty decision calendar;
- exact equality of source interval start/end for both instruments;
- source freshness at the earliest decision date strictly after the interval end (00:05 UTC), capped at three calendar days;
- continuity breaks and missing exact intervals;
- pair-level counts of eligible non-overlapping 80-observation blocks.

A gate PASS means structural data readiness only. A pair with fewer than 30 valid blocks is retained as INSUFFICIENT; it is not silently removed from the seven-pair family.

## 3. Run P5

Only after Data Gate reports PASS:

```powershell
python -m scripts.global_macro_research.stage2_p5_experiment
```

The runner refuses to proceed if the gate is missing, not PASS, or its database lineage no longer matches the current local databases.

For each pair:
- exact common intervals are split into continuous segments;
- segments shorter than 160 observations are excluded from both observed and shifted samples;
- each remaining segment is partitioned from its own beginning into non-overlapping 80-observation blocks;
- the first 60 observations form the past dependence feature;
- the final 20 observations form the future H20 dependence target;
- each block is rejected if the target's 00:05 UTC availability is not strictly later than feature availability;
- correlations are Fisher-z transformed for the slope statistic;
- 9,999 circular shifts are generated with seed 29;
- each shift is within each eligible continuous segment, with both shift and complement at least 80 observations;
- the block containing the circular wrap discontinuity is excluded;
- empirical one-sided shift p-values are Holm-adjusted across the fixed family of seven pairs at 5%.

The implementation keeps the confirmatory family at seven even when a pair is INSUFFICIENT: such a pair receives p=1 for Holm adjustment rather than shrinking the family.

## 4. Local outputs

- `docs/research/global_macro_trading/reports/stage2_p5_results.md`
- `data/gm_dataset/stage2_batch5/p5/pair_blocks.csv`
- `data/gm_dataset/stage2_batch5/p5/circular_shift_null.csv`
- `data/gm_dataset/stage2_batch5/p5/pair_summary.csv`
- `data/gm_dataset/stage2_batch5/p5/run_metadata.json`

The circular-shift CSV stores all 9,999 null slopes per tested pair and the segment-specific offsets used in each replication. This makes the randomization reproducible and inspectable.

SQLite databases are read-only. Do not commit local databases, gate JSON, predictions, null distributions, or other machine outputs.

## 5. Verdicts and interpretation

Pair-level verdicts:
- SURVIVED: observed slope is positive and the Holm-adjusted circular-shift p-value is below 0.05.
- KILLED: data requirements pass, but the positive-slope/significance criteria fail.
- INSUFFICIENT: fewer than 30 valid non-overlapping blocks, or the observed/null statistic cannot be estimated.

SURVIVED supports only a positive past-to-future dependence association beyond the predeclared circular-shift null. It does not prove causality, economic value, tradability, or out-of-sample deployment performance.

A code commit is not evidence that local unit tests, Data Gate, or the experiment have run. Record runtime status only after inspecting the user's local outputs.


## 6. Diagnose the reported survivor

After P5 has completed and the three CSV outputs exist, run:

```powershell
python -m unittest scripts.global_macro_research.tests.test_stage2_p5_diagnostics -v
python -m scripts.global_macro_research.stage2_p5_diagnostics
```

The diagnostic reads the local P5 CSVs and writes:

- `docs/research/global_macro_trading/reports/stage2_p5_diagnostics.md`

It does not rerun P5 or change its frozen design. It checks that the NASDAQ100/S&P500 observed slope, empirical p-value, and seven-pair Holm adjustment reproduce from the saved artifacts; verifies the 9,999 null rows and replication IDs; summarizes the null distribution; inspects chronological halves/thirds descriptively; and measures single-block influence with leave-one-block-out slopes and leverage/residual flags.

Chronological slices and influence checks are descriptive only. No slice-specific p-values, new verdicts, parameter searches, or changes to the confirmatory family are introduced. The script does not need the SQLite databases and does not upload or transmit any CSV data.
