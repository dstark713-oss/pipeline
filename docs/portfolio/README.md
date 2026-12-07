# Portfolio decision reports

Generated portfolio-level evidence reports live here. The canonical local entry point is `python scripts/portfolio/run.py`; it refreshes `latest.md` from existing local PIT panel and current quant report. Generated machine-readable artifacts belong under `data/output/portfolio_review/` and are not committed.


## Current allocation work

- `quant_candidate_marginal_review_2026-12-07.md`: first-pass fundamental screen for SIBN, FESH, DOMRF, CNRU and FLOT, plus portfolio-relative comparison against SBMM and existing SBER exposure.
- `decision_2026-12-07_reopened.md`: superseding record that the prior interim no-trade wording was not accepted and the 5% sizing heuristic is retired.
- The runner consumes existing RS ranks without recalculating the completed RS validation and adds 252-session historical single-name risk diagnostics. These do not alone determine position size.
