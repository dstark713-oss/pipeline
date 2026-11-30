# RC-001 Part 2.1: Missingness diagnostic

Classification only. No returns are imputed and no alternative portfolio path is calculated.

## Scheduled rebalance dates

- Scheduled horizon/date pairs: 1,462
- Signal exists: 1,303
- No signal: 159

## Signal-date status

| signal_status                          |   dates |
|:---------------------------------------|--------:|
| insufficient_valid_rv_or_cross_section |     604 |
| no_available_panel_bars                |       6 |
| signal_generated                       |    4880 |

## Missing held-security returns

|   horizon | capital_mode   |   excluded_top_fraction |   invalid_portfolio_days | reason                                      |   security_day_count |
|----------:|:---------------|------------------------:|-------------------------:|:--------------------------------------------|---------------------:|
|         5 | baseline       |                   nan   |                      612 | invalid_or_nonpositive_source_close         |                  200 |
|         5 | baseline       |                   nan   |                      612 | missing_current_source_bar                  |                   82 |
|         5 | baseline       |                   nan   |                      612 | pit_membership_boundary_valid_source_return |                  505 |
|         5 | cash           |                     0.2 |                      454 | missing_current_source_bar                  |                   65 |
|         5 | cash           |                     0.2 |                      454 | invalid_or_nonpositive_source_close         |                  153 |
|         5 | cash           |                     0.2 |                      454 | pit_membership_boundary_valid_source_return |                  365 |
|         5 | redistribute   |                     0.2 |                      454 | missing_current_source_bar                  |                   65 |
|         5 | redistribute   |                     0.2 |                      454 | invalid_or_nonpositive_source_close         |                  153 |
|         5 | redistribute   |                     0.2 |                      454 | pit_membership_boundary_valid_source_return |                  365 |
|         5 | cash           |                     0.4 |                      354 | missing_current_source_bar                  |                   50 |
|         5 | cash           |                     0.4 |                      354 | invalid_or_nonpositive_source_close         |                  111 |
|         5 | cash           |                     0.4 |                      354 | pit_membership_boundary_valid_source_return |                  286 |
|         5 | redistribute   |                     0.4 |                      354 | missing_current_source_bar                  |                   50 |
|         5 | redistribute   |                     0.4 |                      354 | invalid_or_nonpositive_source_close         |                  111 |
|         5 | redistribute   |                     0.4 |                      354 | pit_membership_boundary_valid_source_return |                  286 |
|         5 | cash           |                     0.6 |                      263 | missing_current_source_bar                  |                   35 |
|         5 | cash           |                     0.6 |                      263 | invalid_or_nonpositive_source_close         |                   74 |
|         5 | cash           |                     0.6 |                      263 | pit_membership_boundary_valid_source_return |                  201 |
|         5 | redistribute   |                     0.6 |                      263 | missing_current_source_bar                  |                   35 |
|         5 | redistribute   |                     0.6 |                      263 | invalid_or_nonpositive_source_close         |                   74 |
|         5 | redistribute   |                     0.6 |                      263 | pit_membership_boundary_valid_source_return |                  201 |
|         5 | cash           |                     0.8 |                      135 | missing_current_source_bar                  |                   17 |
|         5 | cash           |                     0.8 |                      135 | invalid_or_nonpositive_source_close         |                   29 |
|         5 | cash           |                     0.8 |                      135 | pit_membership_boundary_valid_source_return |                  107 |
|         5 | redistribute   |                     0.8 |                      135 | missing_current_source_bar                  |                   17 |
|         5 | redistribute   |                     0.8 |                      135 | invalid_or_nonpositive_source_close         |                   29 |
|         5 | redistribute   |                     0.8 |                      135 | pit_membership_boundary_valid_source_return |                  107 |
|        20 | baseline       |                   nan   |                     1439 | invalid_or_nonpositive_source_close         |                  333 |
|        20 | baseline       |                   nan   |                     1439 | missing_current_source_bar                  |                  351 |
|        20 | baseline       |                   nan   |                     1439 | pit_membership_boundary_valid_source_return |                 1441 |
|        20 | cash           |                     0.2 |                     1130 | invalid_or_nonpositive_source_close         |                  267 |
|        20 | cash           |                     0.2 |                     1130 | missing_current_source_bar                  |                  286 |
|        20 | cash           |                     0.2 |                     1130 | pit_membership_boundary_valid_source_return |                  964 |
|        20 | redistribute   |                     0.2 |                     1130 | invalid_or_nonpositive_source_close         |                  267 |
|        20 | redistribute   |                     0.2 |                     1130 | missing_current_source_bar                  |                  286 |
|        20 | redistribute   |                     0.2 |                     1130 | pit_membership_boundary_valid_source_return |                  964 |
|        20 | cash           |                     0.4 |                      920 | missing_current_source_bar                  |                  223 |
|        20 | cash           |                     0.4 |                      920 | invalid_or_nonpositive_source_close         |                  208 |
|        20 | cash           |                     0.4 |                      920 | pit_membership_boundary_valid_source_return |                  737 |
|        20 | redistribute   |                     0.4 |                      920 | missing_current_source_bar                  |                  223 |
|        20 | redistribute   |                     0.4 |                      920 | invalid_or_nonpositive_source_close         |                  208 |
|        20 | redistribute   |                     0.4 |                      920 | pit_membership_boundary_valid_source_return |                  737 |
|        20 | cash           |                     0.6 |                      737 | missing_current_source_bar                  |                  139 |
|        20 | cash           |                     0.6 |                      737 | invalid_or_nonpositive_source_close         |                  154 |
|        20 | cash           |                     0.6 |                      737 | pit_membership_boundary_valid_source_return |                  544 |
|        20 | redistribute   |                     0.6 |                      737 | missing_current_source_bar                  |                  139 |
|        20 | redistribute   |                     0.6 |                      737 | invalid_or_nonpositive_source_close         |                  154 |
|        20 | redistribute   |                     0.6 |                      737 | pit_membership_boundary_valid_source_return |                  544 |
|        20 | cash           |                     0.8 |                      389 | invalid_or_nonpositive_source_close         |                   53 |
|        20 | cash           |                     0.8 |                      389 | missing_current_source_bar                  |                   56 |
|        20 | cash           |                     0.8 |                      389 | pit_membership_boundary_valid_source_return |                  311 |
|        20 | redistribute   |                     0.8 |                      389 | invalid_or_nonpositive_source_close         |                   53 |
|        20 | redistribute   |                     0.8 |                      389 | missing_current_source_bar                  |                   56 |
|        20 | redistribute   |                     0.8 |                      389 | pit_membership_boundary_valid_source_return |                  311 |
|        60 | baseline       |                   nan   |                     2275 | missing_current_source_bar                  |                  977 |
|        60 | baseline       |                   nan   |                     2275 | invalid_or_nonpositive_source_close         |                  615 |
|        60 | baseline       |                   nan   |                     2275 | missing_previous_source_bar                 |                    2 |
|        60 | baseline       |                   nan   |                     2275 | pit_membership_boundary_valid_source_return |                 2885 |
|        60 | cash           |                     0.2 |                     1899 | missing_current_source_bar                  |                  729 |
|        60 | cash           |                     0.2 |                     1899 | invalid_or_nonpositive_source_close         |                  457 |
|        60 | cash           |                     0.2 |                     1899 | missing_previous_source_bar                 |                    2 |
|        60 | cash           |                     0.2 |                     1899 | pit_membership_boundary_valid_source_return |                 2046 |
|        60 | redistribute   |                     0.2 |                     1899 | missing_current_source_bar                  |                  729 |
|        60 | redistribute   |                     0.2 |                     1899 | invalid_or_nonpositive_source_close         |                  457 |
|        60 | redistribute   |                     0.2 |                     1899 | missing_previous_source_bar                 |                    2 |
|        60 | redistribute   |                     0.2 |                     1899 | pit_membership_boundary_valid_source_return |                 2046 |
|        60 | cash           |                     0.4 |                     1470 | missing_current_source_bar                  |                  490 |
|        60 | cash           |                     0.4 |                     1470 | invalid_or_nonpositive_source_close         |                  367 |
|        60 | cash           |                     0.4 |                     1470 | missing_previous_source_bar                 |                    2 |
|        60 | cash           |                     0.4 |                     1470 | pit_membership_boundary_valid_source_return |                 1340 |
|        60 | redistribute   |                     0.4 |                     1470 | missing_current_source_bar                  |                  490 |
|        60 | redistribute   |                     0.4 |                     1470 | invalid_or_nonpositive_source_close         |                  367 |
|        60 | redistribute   |                     0.4 |                     1470 | missing_previous_source_bar                 |                    2 |
|        60 | redistribute   |                     0.4 |                     1470 | pit_membership_boundary_valid_source_return |                 1340 |
|        60 | cash           |                     0.6 |                     1200 | missing_current_source_bar                  |                  265 |
|        60 | cash           |                     0.6 |                     1200 | invalid_or_nonpositive_source_close         |                  264 |
|        60 | cash           |                     0.6 |                     1200 | pit_membership_boundary_valid_source_return |                 1005 |
|        60 | cash           |                     0.6 |                     1200 | missing_previous_source_bar                 |                    1 |
|        60 | redistribute   |                     0.6 |                     1200 | missing_current_source_bar                  |                  265 |
|        60 | redistribute   |                     0.6 |                     1200 | invalid_or_nonpositive_source_close         |                  264 |
|        60 | redistribute   |                     0.6 |                     1200 | pit_membership_boundary_valid_source_return |                 1005 |
|        60 | redistribute   |                     0.6 |                     1200 | missing_previous_source_bar                 |                    1 |
|        60 | cash           |                     0.8 |                      736 | invalid_or_nonpositive_source_close         |                   94 |
|        60 | cash           |                     0.8 |                      736 | missing_current_source_bar                  |                   70 |
|        60 | cash           |                     0.8 |                      736 | pit_membership_boundary_valid_source_return |                  649 |
|        60 | cash           |                     0.8 |                      736 | missing_previous_source_bar                 |                    1 |
|        60 | redistribute   |                     0.8 |                      736 | invalid_or_nonpositive_source_close         |                   94 |
|        60 | redistribute   |                     0.8 |                      736 | missing_current_source_bar                  |                   70 |
|        60 | redistribute   |                     0.8 |                      736 | pit_membership_boundary_valid_source_return |                  649 |
|        60 | redistribute   |                     0.8 |                      736 | missing_previous_source_bar                 |                    1 |

## Interpretation

A valid adjusted-close pair in the full source but absent/invalid in the PIT panel identifies a panel-boundary or panel-flag artifact. Missing current/previous source bars remain genuine source-coverage gaps. No performance metrics are recomputed.
