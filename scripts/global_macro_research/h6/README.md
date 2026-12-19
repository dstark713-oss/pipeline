# H6 package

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
