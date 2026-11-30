# RC-001 Part 2.1: Missingness diagnostic (pre-fix implementation)

**Status: historical diagnostic only. Superseded by the corrected full-history Part 2 source contract.**

The diagnostic established that the old Part 2 implementation used a PIT-membership-limited panel as its price-history source. It classified many held-security return gaps as PIT-boundary artifacts and also found source-level missing/invalid prices.

Its counts are observations from the pre-fix implementation. They must not be carried forward as corrected portfolio coverage or performance evidence. The corrected Part 2 run now uses full `adjusted_daily_bars` history for formation RV and holding-period returns, while PIT membership gates only formation-date eligibility.

The earlier signal-date counts (1,303 signal horizon/date pairs and 159 without a signal) are also pre-fix and must be recalculated after the source correction. The 604 insufficient-RV dates reflected the old membership-limited lookback and are not a current estimate of valid signal coverage.

Next run:

```bash
python -m scripts.experiments.rc001.part2.run
```

The corrected run's report and metadata are the only valid basis for completing RC-001 Part 2.
