# Selector Stage II — Oracle report (superseded)

**Status:** This first-pass report is retained only as an audit trail. Do not use its score comparisons or infer that T4 outperformed the hindsight Oracle.

The initial aggregation counted every decision date as a valid score date, including dates where H3-B OOS volatility was unavailable. It also compared the score-selected result against a full-universe hindsight benchmark, even when the candidate score ranked only a smaller H3-B-covered subset. Those are different samples. In particular, a T4 top-1 return greater than the full-universe hindsight top-1 is not a valid result.

The Oracle implementation has been corrected to:
- count only dates with a valid score and report mean eligible instruments per date;
- recompute the hindsight top-1 on the exact same date/instrument cross-section as each score;
- report matched hindsight headroom and candidate selection regret;
- bootstrap the selected spread, matched headroom and regret;
- apply non-overlapping-origin sensitivity only to valid score dates;
- distinguish a negative score-selected top-1 from an all-negative cross-section;
- exclude T4b Gaussian ES from independent score comparisons because it is a constant positive rescaling of T4a;
- display repository-relative source paths rather than local absolute paths.

The row-level panel from the initial run is sufficient to rebuild the corrected diagnostics. Run from the repository root:

```bash
python -m scripts.global_macro_research.selector.oracle --rebuild-matched --elapsed-seconds 1486.57 --panel-rows 458456
```

This reads the existing `data/gm_dataset/selector_oracle/oracle_target_panel.csv`; it does not rerun raw-data loading or the full Oracle. It rewrites the matched date metrics, bootstrap inference, non-overlapping summary, manifest and Markdown report in the local output directory.

The corrected report must be reviewed before Stage II is interpreted or Stage III begins. No Oracle metric is forecast skill, executable PnL or evidence of net profitability.
