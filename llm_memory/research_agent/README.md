# Research Agent Context

**Last consolidated:** 2026-12-08

This directory contains the compact operating context for the Research Agent. It is not a transcript or experiment archive. Detailed research history lives in `docs/research/RESEARCH_JOURNAL.md`; experiment designs and result reports remain beside their code.

## Read order

1. [CONTEXT.md](CONTEXT.md) — role, authority, workflow, data and methodological invariants.
2. [KNOWLEDGE.md](KNOWLEDGE.md) — reusable findings, frozen conclusions and interpretation boundaries.
3. [CURRENT_STATE.md](CURRENT_STATE.md) — active tool, current checkpoint and next action.
4. [Research Journal](../../docs/research/RESEARCH_JOURNAL.md) — chronological research record.

## Source of truth

- Code and committed reports define repository state.
- User-run outputs are not independently reproduced unless an execution record says so.
- Distinguish: GitHub verified, user-run/user-reported, code-inspected-not-run, and hypothesis.
- Do not infer successful runtime validation from code inspection.
- Keep raw databases, parquet files, caches and generated machine outputs local and out of Git.

Only maintain these four files in this context directory. Rewrite them when the project state changes; do not create a new Markdown file for every checkpoint or discussion.
