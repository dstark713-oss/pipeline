# Portfolio decision reports

Generated portfolio-level evidence reports live here. The canonical local entry point is `python scripts/portfolio/run.py`; it refreshes `latest.md` from the existing local PIT panel and current quant report. Generated machine-readable artifacts belong under `data/output/portfolio_review/` and are not committed.

## Current allocation work

- `quant_candidate_marginal_review_2026-12-07.md`: completed two-candidate marginal-capital review. **Only SIBN and CNRU remain active candidates**; all other equity candidates are out of scope for this sprint. The review compares both against SBMM using external SBMM data because no SBMM price series exists in the equity dataset.
- `decision_2026-12-07_reopened.md`: decision history, including rejection of the earlier incomplete interim no-trade wording and retirement of the 5% sizing heuristic. The 7 December two-candidate review supersedes the earlier candidate shortlist.
- `latest.md`: raw portfolio/risk snapshot from the runner. It is an evidence input, not the final candidate decision; it may retain broad watchlist and historical diagnostics.
- The runner consumes existing RS ranks without recalculating the completed RS validation and adds 252-session historical single-name risk diagnostics. These do not alone determine position size.
- The T series is known to contain an unadjusted reverse split. Its return and drawdown metrics are invalid; this is logged as a research-process/data-quality incident. No correction or rerun is authorized in the current sprint.
- Ridge OOS/model/features/monitoring remain unchanged.
