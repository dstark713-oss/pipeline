# H6 package

**Status (2026-12-20):** Phase 1 Matching + Random TOP-5 is closed; the user-reported unit suite passed 10/10 and the descriptive report is reviewed. Phase 2 Elastic Net protocol is owner-approved and implementation is committed. Phase 2 user-run unit tests and experiment remain pending; no test or OOS execution is claimed by the assistant. Phase 3 remains locked until Phase 2 is reviewed and closed.

All H6 implementation files and tests stay under this package. Phase 2 is a separate subpackage at `h6/linear/`; do not collapse modules into a monolithic script or move them to the parent research directory.

## Phase 1: Matching and Random TOP-5

Synthetic tests:

~~~powershell
python -m unittest scripts.global_macro_research.h6.tests.test_baselines -v
~~~

Run:

~~~powershell
python -m scripts.global_macro_research.h6.run_baselines
~~~

Machine-readable outputs: `data/gm_dataset/h6_baselines/`.

## Phase 2: Elastic Net linear layer

The package/module map, feature definitions, availability gates, tuning protocol and commands are documented in `h6/linear/README.md`.

Run focused tests:

~~~powershell
python -m unittest discover -s scripts/global_macro_research/h6/linear/tests -v
~~~

Run the Phase 2 experiment only after the focused tests pass:

~~~powershell
python -m scripts.global_macro_research.h6.linear.run_linear
~~~

Machine-readable outputs: `data/gm_dataset/h6_linear/`.

Human-readable local report: `docs/research/global_macro_trading/reports/h6_phase2_linear_report.md`.

The processed and decision-panel SQLite databases are read-only. Phase 2 performs no inferential testing, portfolio simulation or Selector promotion. Phase 3 is not authorized to start until Phase 2 tests and user-run results have been reviewed.


## Shared Market State (H6)

The separate shared-state architecture is implemented under `h6/shared_state/` and follows the approved sequence M0 → M1 → M2 → M3. M0 code is committed; local synthetic tests and the M0 run are pending user execution. M1 remains locked until M0 is reviewed.

Module details and commands: `h6/shared_state/README.md`.

Run M0 synthetic tests:

~~~powershell
python -m unittest scripts.global_macro_research.h6.shared_state.tests.test_m0 -v
~~~

Run M0:

~~~powershell
python -m scripts.global_macro_research.h6.shared_state.run_m0
~~~

Machine outputs: `data/gm_dataset/h6_shared_state/`. Human report: `docs/research/global_macro_trading/reports/h6_shared_market_state_report.md`.

Do not commit generated machine outputs. M0 does not fit PCA/GMM/HMM, run inference or execute OOS evaluation.
