# C9 — System Architecture and Runtime Design

**Status:** OWNER_APPROVED — 2026-12-23  
**Companion:** [C9 technical specification](c9_factor_residual_decomposition_spec.md)  
**Implementation:** C9.1 authorized under this architecture; confirmatory OOS remains separately gated

## 1. Design principles

C9 is a bounded research package inside the existing Global Macro codebase, not a second data platform.

- Reuse the processed SQLite database and canonical PIT decision panel.
- Do not copy, rebuild or independently maintain the source data foundation.
- Separate deterministic transformations, statistical estimators, labels, models, inference and reporting.
- Keep large databases, derived runtime panels, caches and checkpoints local and out of Git.
- Commit source, tests, configuration contracts and Markdown reports only.
- Keep the implementation small: one module per responsibility, not one module per tiny function.

## 2. Proposed repository layout

```text
scripts/
  global_macro_research/
    c9/
      __init__.py
      config.py                 # frozen constants, IDs, paths, model and gate config
      inputs.py                 # read-only load, schema/version checks, fingerprints
      panel.py                  # one-time exact interval alignment and eligibility masks
      decomposition.py          # expanding OLS, intercept, FACTOR/RESIDUAL
      component_eda.py          # targeted diagnostics for the four derived series
      features.py               # owner-frozen component and matched-baseline features
      labels.py                 # H5/H20 future component labels and purge metadata
      model.py                  # fixed Logistic Regression and train-only scaling
      walk_forward.py           # monthly expanding folds, OOS predictions, resume
      inference.py              # metrics, HAC/Bartlett and Holm(8)
      report.py                 # Markdown report assembly and artifact checks
      run_components.py         # C9.1 entry point
      run_component_eda.py      # C9.2 entry point
      run_labels.py             # C9.3 entry point
      run_confirmatory.py       # C9.4 entry point
      tests/
        test_inputs.py
        test_panel.py
        test_decomposition.py
        test_component_eda.py
        test_labels.py
        test_model.py
        test_walk_forward.py
        test_inference.py

data/
  gm_dataset/
    c9/                         # local only, excluded from Git
      cache/
      components/
      component_eda/
      labels/
      confirmatory/
        checkpoints/
        predictions/
        diagnostics/
      manifests/

docs/
  research/
    global_macro_trading/
      designs/
        c9_factor_residual_decomposition_spec.md
        c9_architecture.md
      reports/
        c9/
          component_construction_report.md
          component_eda_report.md
          label_support_report.md
          confirmatory_report.md
          final_conclusion.md
```

This is a proposed map, not permission to create every file mechanically. Reuse an existing helper when its contract matches. Do not duplicate generic I/O, fold utilities or report primitives. If implementation shows that two responsibilities are naturally one small module, keep them together.

## 3. Data flow

```text
Existing processed SQLite + canonical decision-panel SQLite
                         |
                         v
             inputs.py / schema checks
                         |
                         v
         panel.py / exact interval alignment
                         |
                         v
      decomposition.py / expanding OLS per target
                         |
              +----------+----------+
              |                     |
              v                     v
       FACTOR series          RESIDUAL series
              |                     |
              +----------+----------+
                         |
                         v
              component_eda.py
                         |
                         v
          features.py / frozen features
                         |
                         v
            labels.py / H5 and H20
                         |
                         v
           walk_forward.py / monthly WF
                         |
               +---------+---------+
               |                   |
               v                   v
        fixed Logistic LR    matched Logistic LR
               |                   |
               +---------+---------+
                         |
                         v
             inference.py / HAC + Holm
                         |
                         v
                 report.py / Markdown
```

Buy & Hold is calculated from the original full target price series over the same OOS date range. It does not pass through the component model pipeline and is not scored as a classifier.

## 4. Runtime and performance plan

The known project pain is repeated expensive work across long walk-forward runs. C9 avoids that pattern by construction. The owner-frozen feature definitions in c9_feature_synthesis.md are immutable during C9.3; no search, ablation-based selection or retuning is permitted.

### A. One-time data preparation

- Open each SQLite source read-only and query only the six required instruments plus the canonical decision grid.
- Validate processing version, panel version, metadata fingerprints and required columns once.
- Convert required columns to typed contiguous NumPy arrays once.
- Build a single integer-keyed map for exact `(start_date, end_date)` intervals; create one eligibility mask. No repeated DataFrame merges or row-wise `iterrows` in the OOS loop.
- Persist the deterministic aligned panel and its manifest locally. Reuse it for component EDA, labels and model runs while its input fingerprint remains unchanged.

### B. Linear-time expanding OLS

A naive implementation that calls a fresh full-history `lstsq` for every observation repeatedly processes the same history and trends toward quadratic work in sample length.

Instead, update expanding sufficient statistics as each eligible row arrives:
- count, sums of X and y;
- cross-products X'X and X'y;
- expanding means and scales.

From these statistics, form the centered/scaled 4×4 factor system, check rank and condition number, solve for four slopes, and derive the intercept. Complexity is linear in observations with a constant-size matrix operation per row. This is algebraically the same expanding OLS. Synthetic tests compare coefficients and fitted contributions against direct `numpy.linalg.lstsq` at selected checkpoints, including near-collinear fixtures.

Do not use a naive inverse of X'X. Use a stable linear solve, float64, explicit finite/rank checks and numerical-equivalence tests. If the measured numerical error exceeds tolerance, switch to an incremental QR implementation rather than weakening the rank/condition gate.

### C. Reuse features and folds

- Construct each component's historical feature matrix once; do not rebuild rolling windows inside every monthly fold.
- Reuse the same frozen feature arrays for H5/H20 where definitions overlap.
- Fit train-only RobustScaler once per model/fold; never fit it on OOS.
- No hyperparameter search, nested CV, bootstrap search or duplicate model branches.
- Run the eight C9 cells and eight matched-baseline cells on the same fold schedule and dates.
- Generate predictions and diagnostics as arrays; create DataFrames only at artifact/report boundaries.

### D. Checkpoint and resume

Mandatory atomic checkpoint after every fully completed monthly fold. One fold checkpoint contains all completed C9 and matched-baseline cell predictions and diagnostics for that fold.

Manifest binds:
- input and aligned-panel fingerprints;
- implementation/source fingerprint;
- frozen configuration and feature schema;
- fold boundaries and purge rules;
- Python and numerical-library versions.

Write checkpoint to a temporary file, flush/fsync, then atomic replace. Resume only from a contiguous completed-fold prefix. A mismatch or corrupt checkpoint is a hard error; never mix runs. Checkpoints remain local and are not committed.

### E. Parallelism without oversubscription

Default implementation is deterministic sequential execution. Benchmark sequential against bounded cell-level parallelism (maximum four workers) with BLAS/OpenMP threads capped at one per worker. Enable parallelism only if the measured wall time improves materially without excessive memory use or numerical nondeterminism. Do not parallelize inner numerical operations and outer workers simultaneously.

### F. Profiling and runtime budget

Emit phase timers for SQLite load, validation, alignment, transforms, OLS, component EDA, feature construction, labels, each fold/model family, inference, report generation and checkpoint I/O.

Record total and per-phase wall time, peak resident memory, rows/second, model fits/second, checkpoint read/write time and resume time. The first representative run establishes a hardware-specific baseline and a maximum runtime budget. Any optimization must preserve predictions, metrics and inference within predeclared numerical tolerances. No absolute time limit is invented before measuring the owner's machine.

## 5. Expected run products

Local, fingerprinted:
- aligned input panel and eligibility reasons;
- factor/residual component panel and coefficient history;
- targeted component EDA diagnostics;
- labels and purge/support diagnostics;
- monthly checkpoints and OOS prediction tables;
- raw inference results and runtime profile.

Committed, human-readable:
- one Markdown report per major block;
- final C9 conclusion with all eight cell verdicts and explicit reason codes;
- source code and deterministic tests.

Raw databases, caches, intermediate Parquet/CSV, model objects and checkpoints are not committed.

## 6. Acceptance criteria for architecture

- No duplicate data foundation or generic EDA.
- Exact PIT and interval eligibility is traceable row by row.
- Expanding OLS is numerically equivalent to direct OLS on test fixtures.
- Repeated full-history regression and repeated DataFrame joins are absent from hot loops.
- Monthly checkpoint/resume is deterministic and rejects incompatible manifests.
- Performance report identifies the actual bottleneck instead of guessing.
- Any speed optimization preserves registered outputs within numerical tolerance.
