# Current Next Steps — Research Agent

Last updated: 2026-12-04

## Active track: Level 1 Stock Picking

### Stage 3 — Temporal Splits & Baselines (APPROVED; implementation next)

User approved the proposed scheme. Implement the temporal split manifest and baseline calculation, with refinements below treated as part of the approved design.

#### Temporal validation
- Split by source exchange-session dates, never by individual security rows. Every security formed on a date belongs to the same fold.
- Expanding chronological training; four sequential 10% OOS blocks after the initial 50% history; final 10% is a locked holdout.
- Final lockbox is not used for feature/model/hyperparameter choices. It may be reported once for frozen baselines and final frozen model comparison, with no tuning feedback.
- For each horizon H in {5,20,60}, train only on labels fully matured strictly before the first test formation date. Purge training rows whose target interval overlaps test.
- Use horizon-specific purging. Do not discard 60 sessions for H=5 without a demonstrated reason.
- In this expanding forward-only design, a second blanket 60-session embargo is not automatically needed; avoid double-purging beyond label-overlap controls.
- Later folds may incorporate prior OOS dates into training only after their labels have matured. The locked final 10% remains untouched until frozen evaluation.

#### Baselines
1. Frozen RS 240/60 TOP10 selector.
2. 250 reproducible date-wise random TOP10 selections from each formation-date PIT cohort.
3. Equal-weight PIT TOP50 as a cohort/portfolio reference.

Do not conflate per-security ranking metrics with portfolio-level baseline metrics. Random replicates are conditional controls, not independent market histories. Confirm exact frozen RS rebalance cadence and ranking definition from canonical design docs before coding.

#### Modular implementation proposal (approved)
- scripts/experiments/stock_picking/splits.py
- baseline_data.py
- baselines.py
- cli/splits.py
- cli/baselines.py
- synthetic tests for temporal boundaries, label maturity, purge, cohort consistency, reproducibility, random control, and output schemas.
- outputs in data/interim/stock_picking/splits/ and .../baselines/ (ignored/local).
- compact human docs in docs/research/models/.

No monolithic run.py. Do not calculate overlapping formation-date returns as if independent. Portfolio CAGR/Sharpe/MDD require an explicit execution/rebalance protocol and are not implied by the baseline stage.

### Frozen decisions
- Level 1 Stage 1 targets: A future relative return vs frozen formation-date cohort median; B future cross-sectional rank; C future TOP20 membership; horizons 5/20/60.
- Level 1 Stage 2 feature family: ten model features as detailed in 00_CUMULATIVE_KNOWLEDGE.md and design document. Stage 2 user reported script passed.
- Rejected standalone volatility sizing/veto and activity-surprise as core feature families remain closed; no post-hoc search to rescue them.
- No local-data execution claim until user-run outputs or authorized runtime evidence is reviewed.
