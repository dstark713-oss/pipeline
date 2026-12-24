# Research Agent Context

**Last consolidated:** 2026-12-25

Compact operating context for the Research Agent. This is an index, not a transcript or experiment archive.

## Read order

1. [CONTEXT.md](CONTEXT.md) — role, authority, methodological invariants and working constraints.
2. [CURRENT_STATE.md](CURRENT_STATE.md) — current checkpoint, evidence map and next action.
3. [Selector Concept E](../../docs/research/global_macro_trading/reports/selector/selector_concept_e_integrated.md) — approved normative plan; implementation not started at consolidation.
4. [Global Macro Research Journal](../../docs/research/global_macro_trading/JOURNAL.md) — complete chronological history.
5. [KNOWLEDGE.md](KNOWLEDGE.md) — reusable findings from the separate Russian-equity research track only.

## Source of truth

- Code and committed reports define repository state.
- Concept E defines the approved Selector sequence and boundaries.
- The journal preserves decisions, execution history and corrections. **Do not truncate or clean it.**
- User-run outputs are not independently reproduced unless an execution record says so.
- Distinguish approved, committed, user-run, reviewed and runtime-verified evidence.
- Never infer successful runtime validation from code inspection.
- Keep raw databases, Parquet files, caches and bulky machine outputs local and out of Git.

Maintain these four context files only. Update CURRENT_STATE for operational checkpoints; append durable history to the appropriate journal. Do not create a new Markdown file for every checkpoint.
