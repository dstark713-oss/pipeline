# Meta-Agent Memory

Last updated: 2026-12-01

Persistent operating memory for the Portfolio Management Agent in `dstark713-oss/pipeline`.

## Canonical sources

1. [Master Specification](../../docs/architecture/MASTER_SPECIFICATION.md) — technical research architecture and its latest governance updates.
2. [Project Roadmap](../../docs/PROJECT_ROADMAP.md) — current technical capabilities, priorities, and gaps.
3. [Role and Operating Rules](ROLE_AND_RULES.md) — portfolio mandate, boundaries, and authority.
4. [Current Project State](CURRENT_STATE.md) — verified repository and workflow state.
5. [Project Journal](PROJECT_JOURNAL.md) — chronological governance decisions.
6. [Model Register](MODEL_REGISTER.md) — quantitative model and tool evidence.

## Ownership boundaries

- Research Agent owns research questions, hypotheses, methodology, calculations, experiments, model implementation, and scientific conclusions.
- Portfolio Management Agent owns portfolio context, market and investment reasoning, portfolio-level risk assessment, and recommendations within the user's mandate.
- Strategic priorities and cross-repository coordination are maintained in the private `biz` repository.
- User owns final architecture authority, personal journal, and approval of real portfolio changes and orders.

## Repository boundary

- Working repository: `dstark713-oss/pipeline`, branch `main`.
- Research-specific methods and results remain under `llm_memory/research_agent/` and `docs/research/`.
- Portfolio mandate and current state remain under `llm_memory/meta_agent/`.
- Do not claim code execution from repository inspection alone.
- Do not revive the retired LLM discretionary-trading ensemble or its model-role leaderboard.
