# Global Macro research scripts

## Claude C1 — Stage A daily association

Prerequisites: the local processed database and canonical decision-panel SQLite files under data/gm_dataset/.

Run pure-function unit tests:

    python -m unittest scripts.global_macro_research.tests.test_c1_association -v

Run the single hypothesis-specific Stage A pass:

    python -m scripts.global_macro_research.c1_association

Default inputs:
- data/gm_dataset/global_macro_processed.sqlite
- data/gm_dataset/global_macro_decision_panel.sqlite

Default local outputs:
- data/gm_dataset/c1_association/c1_panel.csv
- data/gm_dataset/c1_association/association_results.csv
- data/gm_dataset/c1_association/temporal_stability.csv
- data/gm_dataset/c1_association/own_history_diagnostics.csv
- data/gm_dataset/c1_association/run_metadata.json
- docs/research/global_macro_trading/reports/stage1_c1_association_report.md

The script reads only IMOEX, RGBI, SP500_INDEX, VIX and CNYRUB_TOM. Default inference uses 9,999 circular moving-block bootstrap repetitions with 40-observation blocks. The script does not train a model, optimize thresholds, modify SQLite inputs or run a broad data audit.

Optional smoke-run arguments may reduce bootstrap repetitions, but only the default 9,999-repetition run is the preregistered inference run:

    python -m scripts.global_macro_research.c1_association --bootstrap-repetitions 100 --output-dir data/gm_dataset/c1_association_smoke --report data/gm_dataset/c1_association_smoke/report.md

The smoke run is not an inferential result. Local tests and experiment execution must be reported separately; code being committed does not mean either has run.
