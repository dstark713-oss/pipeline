# Research Agent Context

**Last consolidated:** 2026-12-11

This directory contains the compact operating context for the Research Agent. It is not a transcript or experiment archive. The active program is Global Macro Tool research; earlier Russian-equity research findings remain explicitly separate.

## Read order

1. [CONTEXT.md](CONTEXT.md) — role, authority, workflow and methodological invariants.
2. [CURRENT_STATE.md](CURRENT_STATE.md) — active program, checkpoint and next action.
3. [KNOWLEDGE.md](KNOWLEDGE.md) — reusable findings, primarily from the separate Russian-equity research track.
4. [Global Macro Research Journal](../../docs/research/global_macro_trading/JOURNAL.md) — chronological decisions and results.

## Source of truth

- Code and committed reports define repository state.
- User-run outputs are not independently reproduced unless an execution record says so.
- Distinguish committed, user-run, reviewed, runtime-verified and hypothetical evidence.
- Never infer successful runtime validation from code inspection.
- Keep raw databases, Parquet files, caches and generated machine outputs local and out of Git.

Maintain these four context files only. Do not create a new Markdown file for every checkpoint or discussion; update CURRENT_STATE and record durable history in the appropriate journal.
