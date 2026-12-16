# C4 Tail Risk Module — execution and output architecture

**Status:** OWNER APPROVED / ARCHITECTURE COMMITTED  
**Date:** 2026-12-17  
**Scope:** C4.3 implementation architecture only. This document does not authorize an OOS run or production Selector promotion.

## 1. Architectural invariant

The ten instruments are ten calculation tasks, not ten independent C4 modules. C4 is one logical module with one stable output contract. Internal parallelism must never leak into the downstream ML Selector interface.

The fixed instrument registry always contains all ten tradable instruments:

- IMOEX
- BTC
- ETH
- NASDAQ100
- S&P500
- Copper
- Brent
- Gold
- RGBI
- CNY/RUB

The registry is not reduced when an instrument/model is unavailable or fails. Each instrument and horizon carries an explicit status. Partial success is valid; missing forecasts are represented as missing with a reason, never by dropping keys or changing the schema.

## 2. Bounded execution

- One C4 orchestrator owns data loading, PIT panel construction, fold management, shared fits, task scheduling, collection and final assembly.
- Instrument-level tasks are dispatched to a process pool with **maximum_workers = 5**.
- There are ten instrument tasks. At most five child processes may execute concurrently; remaining tasks wait in the queue and are dispatched as workers become free.
- The worker count is a hard cap, not a target to scale automatically. No pool of ten and no unbounded executor.
- The parent process loads the SQLite inputs and prepares the canonical panel once. Workers receive compact instrument-specific arrays plus immutable fold parameters; workers do not independently reload SQLite or rebuild the global panel.
- The process-pool context is always closed/joined, including exception paths. Worker exceptions become explicit task/model failure statuses and do not silently trigger sequential fallback.
- Numerical-library inner threading must be capped so five processes do not each spawn a large BLAS/OpenMP thread team. The implementation must set worker-local limits (for example via threadpoolctl where available) and document the effective process/thread budget.

## 3. Unit of work and pooled models

One instrument task computes that instrument's C4.3 forecasts for both H5 and H20:

- Quantile Regression, separately by horizon.
- POT-GPD, separately by horizon.

The already implemented baseline forecast adapters (EWMA-Gaussian, Gaussian GARCH and Student-t GARCH) remain part of the same per-instrument result record.

Gaussian GARCH and Student-t GARCH parameter estimation is pooled by design. For each monthly fold, each pooled model is fitted **once** by the orchestrator using the complete eligible training universe. Its immutable fitted parameters are passed to all ten instrument tasks. They are not refitted ten times. Instrument-specific filtering and conditional forecasts remain inside each instrument task.

EWMA retains the existing H3-B semantics and is computed per instrument/origin. QR and POT-GPD are per instrument × horizon. No external triggers or cross-asset predictors are introduced.

## 4. One canonical C4 result

The collector normalizes every worker result into a stable key:

`(decision_date, instrument_id, horizon, model_id)`

It checks duplicate keys, required model rows, valid status vocabulary, finite-value requirements for successful forecasts, and provenance fields. A failed or insufficient model remains in the output with its status and diagnostic reason.

The assembled research artifact is one C4 result object, not C4_BTC, C4_IMOEX, etc. Its schema has:

- module id and schema version;
- decision date / fold metadata;
- module-level status (`OK`, `PARTIAL`, or `FAILED`);
- the fixed ten-instrument registry;
- H5 and H20 records for every instrument;
- each candidate model's VaR(5%), ES(5%) where available, scale/threshold diagnostics and status;
- execution metadata including worker cap, actual maximum concurrency, model fit identifiers and source cutoff.

The module-level status is derived from child statuses, but never hides them. An instrument with only one successful candidate still occupies its canonical registry slot.

## 5. Research output versus Selector contract

Before C4.4 OOS comparison and a later promotion decision, the research output exposes all five candidate models and their statuses. It does **not** invent a single winning forecast. The downstream-facing Selector contract remains one C4 module with a stable schema; its promoted forecast field is explicitly `NOT_PROMOTED` until the model-selection protocol and owner verdict authorize a model.

After a later promotion, the same C4 module contract can expose one selected forecast per instrument/horizon plus provenance identifying the selected model. It still remains one C4 module, irrespective of how many instruments have valid forecasts.

No C4.3 implementation or architecture commit constitutes an OOS model verdict, Selector admission, risk sizing or production integration.

## 6. Failure and resource behavior

- Maximum child processes: five.
- No more than five instrument tasks may be in flight.
- Pooled Gaussian and Student-t fits run once per fold in the parent/orchestrator.
- One worker failure does not cancel unrelated instruments.
- A missing instrument or model never changes the ten-instrument registry or output schema.
- Worker/process errors, optimizer failures, insufficient QR history, POT support failures and invalid GPD support remain explicit statuses.
- No silent Gaussian/EWMA substitution for failed QR/POT or GARCH models.
- Execution metadata records configured and observed worker concurrency. Tests must verify the hard cap and that ten task results assemble into one canonical module.

## 7. C4.3 implementation sequence

1. Implement QR and POT-GPD estimators as pure, independently testable functions.
2. Implement per-instrument/per-horizon origin adapters using the approved PIT panel and train-only transformations/parameters.
3. Add a bounded orchestrator/worker pool (five processes maximum), with pooled GARCH fits computed once per fold.
4. Add result collector, canonical C4 assembler and schema validation.
5. Add synthetic tests for look-ahead barriers, quantile loss/forecast signs, POT threshold and GPD parameter train-only estimation, support/finite-ES conditions, explicit failure propagation, partial assembly, fixed ten-instrument registry, duplicate rejection and worker-cap enforcement.
6. User runs focused tests. No real OOS walk-forward execution until C4.4 comparison and inference protocol is separately frozen.

## 8. Explicitly not included

No C5 joint-tail work, external predictors, new model families, hyperparameter search, portfolio/sizing logic, Selector model choice, OOS execution or production Risk Manager integration.
