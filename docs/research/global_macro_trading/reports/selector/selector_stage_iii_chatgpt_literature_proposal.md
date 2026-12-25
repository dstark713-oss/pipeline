# Stage III — ChatGPT literature-grounded deterministic Selector proposal

**Authoring track:** ChatGPT literature-based (Proposal 2 of 4)  
**Status:** independent literature synthesis and deterministic proposal; not approved, frozen for implementation, or tested.  
**Scope:** deterministic Selector only. This proposal is distinct from the reasoning-based proposal and does not rely on model-internal preferences.

## 1. Research thesis

Use a **hierarchical rank-aggregation and selective-decision architecture** with a strict rule: aggregate only evidence that estimates the same object. Relative-return rankings may be combined with other relative-return rankings; volatility, state probabilities and dependence diagnostics remain typed side channels. A candidate is promoted only when its incremental contribution survives matched, chronological evaluation. Otherwise, shrink toward the simpler baseline or abstain.

This design draws on four literature themes:
1. forecast combination can reduce estimation error, but combination weights are themselves uncertain;
2. equal-weight and shrinkage estimators are serious low-variance benchmarks when samples are small;
3. conditional predictive ability must be tested using information available at forecast time;
4. selective prediction must be evaluated jointly on risk and coverage, not by accuracy among the cases retained.

The literature motivates the architecture, not a claim that it will outperform on this dataset.

## 2. Frozen task boundary

- Primary target: T2, cross-sectional future-return terciles.
- Primary horizon: H20; H5 is secondary.
- Decision timestamp and PIT boundary: 00:05 UTC on D, with only strictly prior and already-available inputs.
- Fixed ten-instrument research universe; volume-only proxies are excluded as price candidates.
- No realized future Oracle outcomes or non-OOS fitted predictions enter live-style decision inputs.
- All proposals retain the same Stage I admission statuses and source contracts. Proposal inclusion cannot promote a source.

## 3. Architecture

### Layer A — Typed source registry

Every record is represented as a typed object:

`(source, version, instrument, horizon, as_of, available_at, type, value, unit, uncertainty, validity, admission_status)`

The registry rejects invalid PIT, stale, malformed or non-lineage-complete records. A source may be used only for the estimand and permission its evidence supports.

### Layer B — Alpha ranking pool

The broad cross-asset ranking pool initially contains H1 pooled inter-class RS20 / H20. The restricted H1 rates/FX RS20 / H20 output is a separate local pairwise pool for RGBI and CNY/RUB, not a general-purpose second vote.

The Alpha pool must not combine:
- a relative rank with an absolute-return forecast;
- a probability with a point estimate;
- volatility level with expected return;
- pairwise dependence with an instrument-level score.

If a future admitted source produces a genuinely comparable relative-return forecast, it may enter the pool only after its scale and target are mapped to the same estimand on historical OOS predictions.

### Layer C — Conservative rank aggregation

For (K) comparable, admitted Alpha sources, transform each valid source output into a within-date percentile rank (q_{i,k,t}), with average ranks for ties. Use a simple equal-weight Borda-style score as the first combination benchmark:

[
S_{i,t}^{EW} = rac{1}{K_t}sum_{k in mathcal{K}_{i,t}} q_{i,k,t}
]

However, partial-source averaging is not allowed to create an unfair advantage. The default comparison uses the common set of sources and instruments; if source availability differs, the output reports coverage and uses an explicit minimum-source rule. A single-source case is reported as the single-source baseline, not described as an ensemble.

If a learned or estimated combination weight is ever considered later, shrink it toward equal weights:

[
w_t^{shrunk} = lambda hat{w}_t + (1-lambda)w^{EW}
]

with (lambda) selected only inside nested chronological training folds. No dynamic weighting is part of this deterministic proposal. Given the present register's limited independent Alpha breadth, the practical initial implementation may collapse to H1 pooled RS20 alone. That is a valid result, not a reason to promote unlike State/Risk sources into the rank pool.

### Layer D — Conditional evidence sidecars

- **State:** H3-A supplies a state descriptor only. Conditional ranking effects may be tested with a predeclared Giacomini–White-style conditional predictive ability test. A state-specific branch is not activated from an in-sample pattern or a post-hoc regime split.
- **Risk:** H3-B supplies volatility-risk annotation. C4 is a derived view of H3-B and is collapsed into the same information family. Neither changes Alpha ranks by default.
- **Dependence:** P5 supplies a pair-specific NASDAQ100/S&P500 dependence warning. It does not become an Alpha penalty or a full covariance matrix.
- **EDA-States and derived features:** quarantine until source-level validation and incremental OOS utility justify admission.

### Layer E — Selective decision and abstention

A selection threshold is not optimized on the full historical sample. Candidate decisions are emitted only when:
1. PIT and lineage checks pass;
2. required Alpha evidence is present;
3. the rank separation/uncertainty criterion, if one is later adopted, was fixed using training data only;
4. coverage remains within the predeclared operating envelope.

Otherwise emit `ABSTAIN` with a reason. Evaluate the risk-coverage curve and compare with random abstention at matched coverage. Report coverage beside every conditional performance metric.

## 4. Why these methods fit the problem

### 4.1 Forecast combination and shrinkage

Bates and Granger (1969) established the forecast-combination problem: distinct forecasts can contain complementary information, but weights depend on unknown forecast-error covariance. Later work emphasizes that estimated combination weights can be unstable and that simple combinations are difficult to beat consistently. Equal weights therefore serve as a low-variance reference; shrinkage toward equal weights is a defensible challenger when estimation is justified.

The critical qualification here is that combination requires comparable forecasts. The current H1 relative ranking, H3-A state probability, H3-B volatility estimate and P5 dependence statistic are not four forecasts of the same target. They cannot be combined into one score merely because each is numeric.

### 4.2 Conditional predictive ability

Giacomini and White (2006) provide a framework for testing whether relative predictive performance varies with information available at forecast time. This supports a future test of whether H3-A state information conditions Alpha ranking quality. It does not license discovering regimes after seeing the evaluation outcomes.

### 4.3 Forecast encompassing and redundancy

Forecast-encompassing logic asks whether one forecast contains information not already present in another. This is more relevant than raw correlation for deciding whether a new source adds value. It also motivates treating H3-B and C4 as one dependent family rather than two independent confirmations.

### 4.4 Selective prediction

Selective prediction studies the trade-off between coverage and error/risk when a system can abstain. A deterministic Selector should therefore report both the quality of selected cases and the fraction of cases it declines. A system that looks accurate only because it abstains on difficult dates must be compared at matched coverage.

## 5. Permissions and source map

| Source | Type | Permission in this proposal |
|---|---|---|
| H1 pooled inter-class RS20 / H20 | Alpha | NOMINATE; primary global ranking input. |
| H1 intra-class rates/FX RS20 / H20 | Restricted Alpha | NOMINATE only inside RGBI/CNY-RUB pair. |
| H3-A | State | INFORM; conditional-use hypothesis only, no immediate hard gate. |
| H3-B | Risk | INFORM / constrain only under a separately frozen rule. |
| C4 | Derived Risk | INFORM; collapsed with H3-B for dependency accounting. |
| P5 | Dependence | INFORM / pair-specific constraint annotation. |
| Four EDA-States cells and EDA-derived pool | Research candidates | QUARANTINE. |
| Rejected, killed, deferred or unavailable inputs | None | EXCLUDE. |

This table is a proposal-level permission map. The canonical Stage I register remains authoritative.

## 6. Deterministic comparison candidates

The proposal should be evaluated as a small, predeclared ladder, not an open-ended search:

1. **L0 — mandatory Dual Momentum baseline:** H5 RS20 + MOM20; H20 RS60 + MOM60.
2. **L1 — H1-only rank:** the admitted pooled RS20 ordering, evaluated under the common target and sample.
3. **L2 — restricted local pair:** rates/FX ranking only for RGBI/CNY-RUB, with no global cross-asset authority.
4. **L3 — typed sidecars:** add H3-A/H3-B/P5 annotations and explicit abstention metadata, without altering the Alpha score.
5. **L4 — conditional branch challenger:** only if a conditional predictive ability hypothesis is frozen before evaluation and enough chronological data exists.

L2-L4 are ablations/challengers, not an instruction to keep every layer. The final candidate is the simplest rung that demonstrates incremental value over L0 under the common comparison gate. If no rung qualifies, L0 remains.

## 7. Evaluation protocol

- Compare on identical decision dates, eligible instruments, horizons and T2 labels.
- Use chronological evaluation and preserve missing timeline positions.
- Use matched-sample paired inference; purge/embargo overlapping target windows where fitted components are involved.
- Report rank-sensitive T2 metrics, top-k regret, selected-group outcomes, coverage/abstention, stability, concentration and risk diagnostics.
- Test incremental source value through ablation and forecast-encompassing/conditional-predictive-ability tests where assumptions are met.
- Apply predeclared multiplicity correction across the full candidate family.
- Do not use gross historical selection outcomes as net PnL or as proof of tradability.
- No proposal is promoted because it wins one isolated metric.

## 8. Falsifiable expectations

1. A rank-combination layer should not be added unless at least two independent admitted Alpha sources with comparable targets are available.
2. H3-A conditioning should improve ranking loss/utility on matched OOS dates and remain stable across chronological blocks; otherwise it stays annotation-only.
3. H3-B/C4 and P5 should not improve Alpha rank quality merely by being included as numeric features; any downstream constraint benefit must be tested separately.
4. Selective abstention should improve the risk-coverage profile relative to random abstention at matched coverage.
5. The final architecture must beat the mandatory Dual Momentum baseline under the predeclared full comparison gate. Otherwise no promotion.

## 9. References

- Bates, J. M., & Granger, C. W. J. (1969). The combination of forecasts. *Operational Research Quarterly*, 20(4), 451–468. https://doi.org/10.1057/jors.1969.103
- Clemen, R. T. (1989). Combining forecasts: A review and annotated bibliography. *International Journal of Forecasting*, 5(4), 559–583. https://doi.org/10.1016/0169-2070(89)90012-5
- Timmermann, A. (2006). Forecast combinations. In *Handbook of Economic Forecasting*, Vol. 1, 135–196. https://doi.org/10.1016/S1574-0706(05)01004-9
- Stock, J. H., & Watson, M. W. (2004). Combination forecasts of output growth in a seven-country data set. *Journal of Forecasting*, 23(6), 405–430. https://doi.org/10.1002/for.928
- Giacomini, R., & White, H. (2006). Tests of conditional predictive ability. *Econometrica*, 74(6), 1545–1578. https://doi.org/10.1111/j.1468-0262.2006.00718.x
- Elliott, G. (2005). Robust inference in the presence of serial correlation. *Review of Economic Studies*, 72(1), 1–26. https://doi.org/10.1111/j.1468-2354.2005.00361.x
- El-Yaniv, R., & Wiener, Y. (2010). On the foundations of noise-free selective classification. *Journal of Machine Learning Research*, 11, 1605–1641. https://www.jmlr.org/papers/v11/el-yaniv10a.html
- Geifman, Y., & El-Yaniv, R. (2017). Selective classification for deep neural networks. *NeurIPS*. https://arxiv.org/abs/1705.08500

## 10. Limits and implementation boundary

The cited literature motivates conservative combination, conditional evaluation and coverage-aware abstention. It does not establish that these methods improve this project's selector. In particular, the current admitted global Alpha pool may contain only one broadly applicable ranking source; if so, the equal-weight ensemble is mathematically unavailable and must not be faked with State/Risk/Dependence variables.

The exact Dual Momentum arithmetic contract remains a prerequisite. This document does not define raw RS/MOM addition, invent MOM lookback semantics, or authorize code, tests, empirical runs, source promotion, portfolio sizing or a Markowitz implementation.
