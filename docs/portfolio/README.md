# Portfolio decision reports

This directory contains dated PM evidence packs and historical decision records. They are not automatically current merely because a file is named `latest.md`.

## Current operating source

The canonical PM mandate, current known holdings, user-proposed 50/50 construction and daily handoff are maintained in:
- `llm_memory/portfolio_agent/CURRENT_STATE.md`
- `llm_memory/portfolio_agent/DAILY_PM_OPERATING_PROTOCOL.md`

Current user workflow: the user refreshes/uploads the dataset and runs RS/Ridge; the PM Agent verifies those exact outputs, checks macro/local narrative and fundamental research, then recommends names and target weights across Russian spot and futures.

Working construction proposal (2026-12-09): 50% Russian spot / 50% futures; spot scaffold is 6.25% NAV each for SBER, T, YDEX, BAZA, OZPH, LKOH, TATN and one OFZ ETF (working candidate SBLB). This is a hypothesis to test, not a compulsory equal-weight rule.

## Historical evidence packs

- `latest.md`: generated risk/quant snapshot with PIT cutoff 2026-12-07. Historical only; not a current target allocation.
- `quant_candidate_marginal_review_2026-12-07.md`: closed SIBN/CNRU marginal review for that date. Not today's active candidate list.
- `decision_2026-12-07_reopened.md`: historical decision correction and audit trail.
- `three_hypotheses_2026-12-09.md`: completed H4/H5/H6 result report. H4 overall INCONCLUSIVE; H5 did not establish a robust stress effect; H6 did not establish incremental BTC/ETH lead-lag value.
- `THREE_HYPOTHESES_DESIGN_2026-12-09.md`: implementation contract for that completed test, retained for reproducibility.

## Scripts

Scripts under `scripts/portfolio/` are bounded PM diagnostics, one-off data repairs and completed hypothesis checks. They do not replace the current user-driven RS/Ridge -> PM review workflow. See that directory's README before running anything.

Historical decisions and reports are retained as audit evidence. They must not override newer user instructions or current state.
