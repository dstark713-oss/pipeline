# H6 package

**Status (2026-12-20):** Phase 1 Matching + Random TOP-5 is implemented and user-run; the 10-test baseline suite passed locally (10/10). Phase 1 is closed for progression to design review of Phase 2. Random TOP-5 realized-outcome aggregates were not included in the reviewed report, so that descriptive benchmark remains uninterpreted. No Phase 2 code is authorized until its design is approved.

All new H6 implementation files and tests belong in this package, not in the parent scripts/global_macro_research/ directory.

## Phase 1: baselines

Synthetic tests:

~~~powershell
python -m unittest scripts.global_macro_research.h6.tests.test_baselines -v
~~~

Matching and random TOP-5 run:

~~~powershell
python -m scripts.global_macro_research.h6.run_baselines
~~~

Default output directory: data/gm_dataset/h6_baselines/.

The source SQLite databases are read-only. The runner does not launch the linear or nonlinear layer and does not perform significance tests.
