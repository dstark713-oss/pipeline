# Hypothesis Research Results

This directory stores compact, decision-relevant results from approved Stage 05 hypothesis investigations.

DM-001's first user-run statistical results and falsification design are documented below. The F1/F2/F5 falsification implementation is published but has not yet been run locally.

DM-001 result destination after the user's local run: `dm001/`. Approved design: `../designs/DM001_RESEARCH_DESIGN_01.md`.

Each report must include:
- hypothesis ID and exact tested statement;
- approved research-design reference;
- code revision, dataset snapshot, execution timestamp, and environment;
- sample definition, coverage, exclusions, and missingness;
- effect sizes, uncertainty intervals, tests, and multiplicity correction;
- temporal and cross-sectional stability;
- confounder/control analysis and alternative explanations;
- economic-value analysis, costs, and baselines;
- limitations and failure modes;
- conclusion: supported, rejected, or inconclusive;
- registry/passport update reference.

Keep raw datasets, row-level exports, SQLite, Parquet, and bulky intermediates outside GitHub.

## DM-001 — Relative-return persistence

- Initial statistical results: [DM001_RESEARCH_REPORT.md](dm001/DM001_RESEARCH_REPORT.md)
- Falsification and applicability review: [DM001_FALSIFICATION_REVIEW_01.md](dm001/DM001_FALSIFICATION_REVIEW_01.md)
- Approved falsification design: [DM001_FALSIFICATION_DESIGN_01.md](../designs/DM001_FALSIFICATION_DESIGN_01.md)
- Falsification report destination after local run: [falsifications/DM001_FALSIFICATION_REPORT.md](dm001/falsifications/DM001_FALSIFICATION_REPORT.md)
- Status: preliminary in-sample statistical support, concentrated in 240-session formation; F1/F2/F5 pending local execution. No OOS or economic validation.
