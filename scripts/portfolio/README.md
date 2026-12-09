# Portfolio-scoped diagnostics and utilities

This directory contains portfolio-specific diagnostics, one-off repair utilities and completed hypothesis checks. It is not the daily PM decision engine and does not refresh the source dataset or execute trades.

## Current PM workflow

The user refreshes/uploads the dataset and runs RS/Ridge. The Portfolio Agent then verifies the actual outputs, compares them with current macro/local narrative and fundamental research, builds candidate names and recommends a target allocation across Russian spot and futures.

Canonical instructions:
- `llm_memory/portfolio_agent/CURRENT_STATE.md`
- `llm_memory/portfolio_agent/DAILY_PM_OPERATING_PROTOCOL.md`

Working construction proposal dated 2026-12-09: 50% Russian spot / 50% futures; spot starting scaffold 6.25% NAV each across seven fundamental equities plus one OFZ ETF. This must be tested against current evidence and whole-portfolio risk.

## Existing utilities and historical checks

- `run.py`: generates a dated portfolio diagnostics/evidence pack from local PIT panel, adjusted SQLite and available RS report. It does not create an approved target allocation.
- `audit_ridge_oos.py`: technical integrity audit of historical Ridge OOS artifacts; completed report is retained.
- `repair_t_split_adjustment.py`: guarded one-off repair for T's 1:10 split in the derived adjusted SQLite. The correction and PIT panel rebuild were completed on 2026-12-09. A future full adjusted-dataset rebuild may reintroduce the uncorrected history; re-audit/reapply the correction before rebuilding the panel.
- `run_hypothesis_sprint.py`: completed 1A/1B/2A sprint; all three hypotheses were rejected for signal use. Do not rerun without a new economic question and explicit reason.
- `run_three_hypotheses.py`: completed H4/H5/H6 run. Results are in `docs/portfolio/three_hypotheses_2026-12-09.md`; H4 was INCONCLUSIVE overall, H5 did not establish a robust effect, H6 did not establish incremental BTC/ETH lead-lag value.
- Unit tests remain with their corresponding utilities/runners.

## Data and execution discipline

- Do not modify Ridge models, folds, features or historical validation artifacts during routine PM review.
- Do not treat RS ranks as expected returns or sizing weights.
- Do not treat historical single-name risk diagnostics as a full portfolio covariance/stress model.
- Keep generated machine outputs under ignored `data/` paths unless a report explicitly requires a tracked artifact.
- No orders, broker actions or allocation changes are performed by these scripts.
