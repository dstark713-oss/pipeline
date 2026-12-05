# Panel Direction — Stage 1/2 Dataset Build

## Scope
Targets and features only. No model fitting, walk-forward validation, predictive-skill test or economic evaluation.

## Target contract
Formation-date PIT cohort is fixed and initially equal-weighted.
Forward return is the arithmetic mean of valid constituent adjusted-price simple returns.
Target retained only when endpoint coverage is at least 80%.
Missing constituent returns are not imputed; valid names are renormalized.
This is a coverage-gated observed-subset proxy, not a complete investable total-return index.
Dividend/total-return completeness is not guaranteed by the adjusted-price target.

## Target summary
 horizon  n_dates  positive_share  mean_target_return  median_coverage  min_coverage
       5     5176        0.551584            0.001105             1.00           0.8
      20     5116        0.563917            0.004145             1.00           0.8
      60     4972        0.576428            0.014875             0.98           0.8

## Feature missingness and distribution
     feature     family  missing_share      mean      std
       r_0_5       core       0.054403  0.001502 0.035707
      r_5_20       core       0.056041  0.006882 0.065143
     r_20_60       core       0.051310  0.025633 0.120902
    r_60_120       core       0.074600  0.038681 0.157139
        s_xs       core       0.064956 -0.011820 0.371437
         v60       core       0.079330  0.208663 0.125775
      v20_60       core       0.086426  0.963425 0.251152
       dd240 challenger       0.051128 -0.209514 0.119396
         b20 challenger       0.060044  0.512625 0.257985
down_share60 challenger       0.064774  0.378557 0.358597
        qs20 challenger       0.060044  0.194921 0.078264
       rho60 challenger       0.031295  0.303316 0.153394

## Feature definitions
     feature     family                    provenance                                                                                                                                        rationale
       r_0_5       core         statistical_structure                                                           Mean constituent simple return over latest 5 sessions using formation-date PIT cohort.
      r_5_20       core         statistical_structure                                                     Mean constituent simple return over non-overlapping block 5 to 20 sessions before formation.
     r_20_60       core         statistical_structure                                                    Mean constituent simple return over non-overlapping block 20 to 60 sessions before formation.
    r_60_120       core         statistical_structure                                                   Mean constituent simple return over non-overlapping block 60 to 120 sessions before formation.
        s_xs       core                   eda_derived Log ratio of current cross-sectional MAD of one-session constituent log returns to its trailing 60-session median for the same formation cohort.
         v60       core                   eda_derived                                        Annualized realized volatility of historical PIT equal-weight daily panel-return series over 60 sessions.
      v20_60       core         statistical_structure                                  Ratio of 20-session to 60-session realized volatility of historical PIT equal-weight daily panel-return series.
       dd240 challenger            explicit_mechanism                              Mean constituent drawdown from each security's trailing 240-session adjusted-price high, including formation close.
         b20 challenger eda_and_statistical_structure                                                        Share of formation-date PIT constituents with positive trailing 20-session simple return.
down_share60 challenger         statistical_structure                                                Share of cross-sectional squared 60-session constituent returns attributable to negative returns.
        qs20 challenger         statistical_structure                                                                    90th minus 10th percentile of constituent trailing 20-session simple returns.
       rho60 challenger eda_and_statistical_structure         Mean pairwise Pearson correlation of constituent daily log returns over 60 sessions; each pair requires at least 45 common observations.

## Limitations
- This report is a construction artifact, not predictive evidence.
- No broad re-audit was run; concrete defects should be fixed when surfaced.
- Historical panel volatility uses each historical date's own PIT cohort.
- S_xs uses the formation-date cohort for its trailing reference distribution.
- rho60 is pairwise-complete mean correlation and requires synthetic validation before modeling.
- Raw Parquet outputs remain local; push this Markdown report for review.
