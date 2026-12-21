# H6 M1 — final outcome and bounded implementation audit

**Date:** 2026-12-22  
**Status:** M1-A KILLED / M1-B KILLED under the registered family-level rule; bounded read-only implementation audit completed.  
**Scope:** documentation of the owner-run real-data results and a static audit of the implementation. No model rerun, no parameter changes, no feature changes, and no new hypotheses.

## 1. Registered real-data result

The owner-run monthly expanding walk-forward covered 13,484 decision dates and 443 monthly folds. Four configurations were evaluated: M1-A/K2, M1-A/K3, M1-B/K2 and M1-B/K3.

Confirmatory inference:
- Fixed family: 140 hypotheses; Holm FWER alpha = 0.05.
- M1 joint tests available: 80/80.
- Holm rejections: 0/80.
- M1-A: 0/40 Holm rejections.
- M1-B: 0/40 Holm rejections.
- The remaining 60 M2/M3 hypotheses were unavailable placeholders with p=1 at the M1 stage.

Local profile stability:
- 70/200 state-profile cells passed local support/direction/concentration/2024+ degradation gates.
- M1-A: 26/100 local passes.
- M1-B: 44/100 local passes.

OOS period ESS support:
- M1-A/K2: 160/160 pass.
- M1-A/K3: 200/240 pass.
- M1-B/K2: 160/160 pass.
- M1-B/K3: 239/240 pass.

OOD diagnostic:
- Median fold OOD share: M1-A 3.571%; M1-B 96.154%.
- Median low-confidence share: 0% for both branches.
- OOD share has no registered standalone cutoff and is not an automatic KILLED criterion. The M1-B result remains a material domain-shift diagnostic, not proof of an implementation defect.

## 2. Registered verdict

The registered local profile gate requires a Holm-significant joint posterior test in addition to the local stability/support criteria. Since there were no Holm rejections in either branch, neither branch has a statistically confirmed profile. Applying the existing family-level rule therefore gives:

- **M1-A: KILLED** for its registered PCA-GMM specification.
- **M1-B: KILLED** for its registered compact-feature GMM specification.

This verdict is specific to the registered specifications and available sample. It does not establish that all market-state or temporal-state models are invalid. No post-hoc rescue, feature substitution, threshold change, or expanded model search is authorized by this result.

## 3. Bounded read-only implementation audit

The audit reviewed the current implementation of:
- future-target construction and strict decision-time cutoff;
- continuity-segment handling;
- train-only scaling/PCA/GMM fitting and OOS transformation;
- fold-specific purging and source-close deduplication for profile baselines;
- posterior/outcome alignment and preservation of the original decision-grid positions when targets are missing;
- Newey-West HAC with Bartlett kernel and horizon-minus-one lag;
- completeness and fixed size of the 140-hypothesis Holm family;
- M1-B train/OOS transformation into the same train-fitted 22-feature coordinate space for OOD diagnostics.

**No concrete implementation defect capable of explaining the zero Holm rejections was identified in this static review.** In particular, no confirmed future leakage, train/OOS fit leakage, target-date misalignment, compressed-gap HAC indexing, or Holm-family omission was found in the reviewed paths.

The M1-B OOD discrepancy was checked at implementation level. Train and OOS coordinates are produced using the same fold-fitted M1-B scaler, and nearest-neighbour distances are calculated within that branch/fold coordinate space. The 96.154% median OOD share is therefore not, by itself, evidence of a scaler mismatch. It may reflect substantial distribution shift; the committed human-readable reports do not contain the individual machine-readable distance rows needed for a deeper numerical decomposition.

## 4. Audit limitations

This was a bounded static code audit, not an independent numerical reproduction of all 80 p-values. The authoritative machine-readable OOS and confirmatory CSV artifacts were not present in the repository tree during review. Consequently:
- exact p-value distributions and individual test samples were not independently recalculated;
- fold-level OOD distances and thresholds were not independently recomputed from raw artifacts;
- no local test suite, real-data WF, or OOS run was executed by the reviewer.

The existing owner-reported test PASS records remain unchanged. No claim of a new test run is made here.

## 5. Decision and next stage

M1 is closed. No code change or rerun is justified by the bounded audit because no reproducible defect was found. The registered M1 outcomes remain KILLED.

The next registered stage is M2, Gaussian HMM. Its design is submitted separately for owner approval. No M2 real-data fit or OOS evaluation is authorized by this report.
