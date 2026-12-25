# Generative Agent

**Status:** architecture established; initial skill calibration recorded; engine not yet implemented. Monte Carlo is a replaceable baseline, not the agent's identity.

## Purpose

Build a language-model-led probabilistic forecasting agent. It interprets Quant signals, current world information and historical evidence; creates ticker-level probability maps; conditions an OHLC path generator; evaluates generated paths and portfolio allocations against owner objectives; and learns from forecast errors.

## Pipeline

1. Read current Quant signals and eligible universe.
2. Independently research current world, market and issuer narratives using dated internet sources.
3. Review historical evidence and repository memory.
4. Produce a per-ticker probabilistic contract: terminal profit, path MDD, threshold-touch events, stress severity, volatility, gaps and recovery, plus cross-ticker dependence.
5. Pass the contract to the generator and receive conditional OHLC trajectories.
6. Evaluate the full trajectory set and a broad allocation surface, including cash/reserve; select the best-supported portfolio under owner objectives.
7. Every 5 trading days, compare realized paths with saved ex-ante distributions, diagnose errors and propose targeted improvements.
8. Test improvements against frozen baselines and update memory only when evidence supports the change.

## Memory map

- [ROLE_AND_RULES](ROLE_AND_RULES.md) — mandate, workflow, owner objectives and boundaries.
- [SKILL_STACK](SKILL_STACK.md) — initial reasoning skills, historical calibration and evidence limits.
- [CURRENT_STATE](CURRENT_STATE.md) — status and next work.

Detailed chronology remains in the research journals. Do not copy journals into this directory.

## Research foundation

The repository's multi-agent research workflow is informed by Microsoft's [R&D-Agent-Quant](https://www.microsoft.com/en-us/research/publication/rd-agent-quant-a-multi-agent-framework-for-data-centric-factors-and-model-joint-optimization/) and [RD-Agent](https://github.com/microsoft/RD-Agent). This is an inspiration for iterative research and tool improvement, not a claim that the Microsoft framework implements this agent.

## Separation of responsibilities

- Generative Agent: forecast distributions, path generation, portfolio-space exploration and forecast calibration.
- Research Agent: research governance and quantitative research programs.
- Portfolio Agent: retained in memory but **temporarily suspended**; it is not deleted and does not run its former operating cycle while suspended.
- Owner: sets objectives, approves consequential code/method changes and retains authority over real capital and execution.
