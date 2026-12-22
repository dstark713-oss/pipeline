# Research Agent Context

**Last consolidated:** 2026-12-23

This directory contains the compact operating context for the Research Agent. It is an operating index, not a transcript or experiment archive.

## Read order

1. [CONTEXT.md](CONTEXT.md) — role, authority, methodological invariants and working constraints.
2. [CURRENT_STATE.md](CURRENT_STATE.md) — current research checkpoint, evidence and next action.
3. [KNOWLEDGE.md](KNOWLEDGE.md) — reusable findings from the separate Russian-equity research track.
4. [Global Macro Research Journal](../../docs/research/global_macro_trading/JOURNAL.md) — complete chronological history.

## Source of truth

- Code and committed reports define repository state.
- The journal preserves decisions, execution history and corrections. **Do not truncate or clean it.**
- User-run outputs are not independently reproduced unless an execution record says so.
- Distinguish approved, committed, user-run, reviewed and runtime-verified evidence.
- Never infer successful runtime validation from code inspection.
- Keep raw databases, Parquet files, caches and bulky machine outputs local and out of Git.

Maintain these four context files only. Do not create a new Markdown file for every checkpoint; update CURRENT_STATE and append durable history to the appropriate journal.
