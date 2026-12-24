# Research Agent Context

**Consolidated:** 2026-12-25 · **Repo:** `dstark713-oss/pipeline` · **Branch:** `main`

This is the operational entry point for Global Macro Research. A context refresh must restore the real project state, not merely announce that memory was updated.

## Mandatory refresh sequence

1. Read this README.
2. Read [CONTEXT.md](CONTEXT.md) for authority, invariants and operating rules.
3. Read [CURRENT_STATE.md](CURRENT_STATE.md) for the exact checkpoint and next task.
4. Read the normative [Selector Concept E](../../docs/research/global_macro_trading/reports/selector/selector_concept_e_integrated.md).
5. Read [Global Macro README](../../docs/research/global_macro_trading/README.md).
6. Read the latest relevant entries in [JOURNAL.md](../../docs/research/global_macro_trading/JOURNAL.md). Trace older entries only when a specific decision/provenance requires it.
7. Open the source report/design/code named by CURRENT_STATE before making claims or changing scope.

A refresh is complete only after these sources are read and reconciled. Generic model memory, prior chat summaries and the phrase “context updated” are not substitutes for repository inspection.

## Authority and evidence

- Concept E is the approved Selector plan; its ordered gates are binding.
- User owns priorities, approvals, capital and real-world execution. Research Agent owns independent methodological judgement and must challenge weak reasoning.
- Repository code, frozen designs, reports and JOURNAL define project state. CURRENT_STATE is the compact operational checkpoint.
- Distinguish approved, committed, owner-run, reviewed and independently runtime-verified evidence.
- Owner convention: absent an explicit FAILED/error report for a reported run, treat the syntax check as passed. Do not repeatedly ask for logs or reopen that status. Do not claim pytest/full-suite/CI execution unless explicitly confirmed.
- Never repeat completed data audit or broad EDA unless repository evidence confirms the prior check was not performed, or a concrete material defect has been demonstrated and scoped.
- Avoid expensive reruns. Reuse existing outputs and checkpoints.

## Artifact boundaries

Machine-readable data/CSV/JSON/row panels/manifests belong in `data/`. Human-readable Markdown belongs in `docs/`. Never place Markdown reports under `data/`. Raw databases, caches and bulky machine outputs remain local and out of Git.

## Files

- [CONTEXT.md](CONTEXT.md): durable operating rules.
- [CURRENT_STATE.md](CURRENT_STATE.md): current research checkpoint.
- [KNOWLEDGE.md](KNOWLEDGE.md): separate Russian-equity research track only; do not transfer its findings to Global Macro without new tests.

Keep these files compact. Put chronological decisions and durable corrections in JOURNAL; keep detailed experiment evidence in its source report/design.
