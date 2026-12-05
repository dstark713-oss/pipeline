# Research Agent Memory

Last updated: 2026-12-04

Persistent research-agent context is owned by this directory in dstark713-oss/pipeline. Do not place this agent's research context in biz, Meta-Agent memory, or another agent's context repository.

## Canonical files
1. 01_ROLE_AND_RULES.md — role, boundaries, permissions.
2. RESEARCH_WORKFLOW.md — approval-gated stage protocol.
3. 00_CUMULATIVE_KNOWLEDGE.md — consolidated findings and frozen decisions.
4. 02_DATASET_PIPELINE.md — dataset/source state.
5. 03_PRIMITIVE_RESEARCH.md — primitive research history.
6. 04_REFRESH_MECHANISM.md — refresh behavior.
7. 05_NEXT_STEPS.md — current active work and immediate action.
8. 06_ML_DIRECTION_FEATURE_RESEARCH.md — feature/model track history and current Level1 successor.
9. RESEARCH_JOURNAL.md — chronological research record.
10. CHANGELOG.md — memory changes.

## Source of truth and evidence labels
Committed code/docs define repository state; user-run local outputs are not independently rerun by the assistant. Distinguish GitHub verified, user-reported, code-inspected, runtime-tested, and hypothesized claims. Local raw data and parquet/sqlite outputs remain outside GitHub.

## Current status
Level 1 Stock Picking Stage 1 targets and Stage 2 features are committed. User reports Stage 2 execution passed. Stage 3 Temporal Splits & Baselines is approved and is the next implementation. See 05_NEXT_STEPS.md.

Research context stays here. Business strategy and monetization framing may be referenced at a high level in biz, but technical research facts, experiment histories, model designs, results, checkpoints, and next-step research plans do not belong there.


## Current status (2026-12-06)
Level 1 Stage 5 supports Target B + Ridge H20 as the current selector candidate. The Ridge H20 portfolio test has been user-run and reviewed. The current operational task is the one-click RS/Ridge signal generator and degradation monitor; implementation is committed, but local runtime validation is pending. See 10_CURRENT_SIGNAL_TOOL.md.