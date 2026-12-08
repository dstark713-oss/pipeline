# MOEX Session and Calendar Diagnostics

- Generated UTC: 2026-12-08T20:04:58Z
- Candidate-gap coverage checked through: 2026-12-01
- Database: C:\Users\Danil\Desktop\pipeline\data\gm_dataset\global_macro.sqlite
- Read-only: true
- Scope: five MOEX instruments; weekend-labelled rows, session-regime classification, candidate next-date mapping and weekday-gap inventory.
- Raw SQLite candles and source payloads are not modified.

## Executive summary

| Instrument | Rows | First date | Last date | Weekend labels | Partial rows | Weekday-gap ranges |
| --- | --- | --- | --- | --- | --- | --- |
| CNYRUB_TOM | 3432 | 2013-04-15 | 2026-12-04 | 9 | 0 | 106 |
| IMOEX | 7330 | 1997-09-22 | 2026-12-06 | 60 | 0 | 235 |
| RGBI | 6041 | 2002-12-30 | 2026-12-06 | 82 | 0 | 190 |
| CNYRUBF | 1173 | 2022-04-26 | 2026-12-07 | 4 | 1 | 29 |
| IMOEXF | 782 | 2023-11-14 | 2026-12-07 | 6 | 1 | 19 |

Counts are descriptive. Candidate weekday gaps include dates after the last stored candle through the coverage-end date. They are not confirmed missing sessions until checked against the instrument-specific official calendar and source coverage.

## Session regime rules used for IMOEX weekend labels

| Date range | Diagnostic classification | Treatment for first-cycle processing |
| --- | --- | --- |
| Before 2025-03-01 | Historical special/shifted day or label artifact | Manual review; do not infer a standard weekend close. |
| 2025-03-01 to 2025-06-27 | Weekend stock trading existed; index semantics unresolved | Quarantine weekend IMOEX rows pending source/session identity. |
| 2025-06-28 to 2026-09-25 | IMOEX2 additional-session regime | Quarantine ordinary weekend additional-session observations from official IMOEX close. |
| 2025-11-01 | Official working Saturday | Treat as regular main-session IMOEX; not IMOEX2 or a weekend additional session. |
| From 2026-09-26 | All-session index calculation regime | Preserve event date; candidate mapping to first following observed weekday IMOEX row. |

The dates above encode the already documented MOEX regime decisions. This script does not fetch or certify an official exchange calendar.

## Weekend-labelled observations

Every Saturday/Sunday-labelled row from CNYRUB_TOM, IMOEX, RGBI, CNYRUBF and IMOEXF is listed. Official working Saturdays are distinguished from additional weekend sessions. Source payload identity fields are surfaced when present.

### CNYRUB_TOM: 9 rows
| Event date | Weekday | Candle end | Open | High | Low | Close | Regime | Interpretation | Candidate research date | Payload identity | Full source payload |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016-02-20 | Saturday | 2016-02-20 23:59:59 | 11.68 | 12.1596 | 11.0401 | 11.7 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":11.68,"close":11.7,"high":12.1596,"low":11.0401,"value":null,"volume":null,"begin":"2016-02-20 00:00:00","end":"2016-02-20 23:59:59"} |
| 2018-04-28 | Saturday | 2018-04-28 23:59:59 | 9.81 | 9.933 | 9.81 | 9.919 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":9.81,"close":9.919,"high":9.933,"low":9.81,"value":null,"volume":null,"begin":"2018-04-28 00:00:00","end":"2018-04-28 23:59:59"} |
| 2018-06-09 | Saturday | 2018-06-09 23:59:59 | 9.8 | 10.0 | 9.616 | 9.6251 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":9.8,"close":9.6251,"high":10,"low":9.616,"value":null,"volume":null,"begin":"2018-06-09 00:00:00","end":"2018-06-09 23:59:59"} |
| 2018-12-29 | Saturday | 2018-12-29 23:59:59 | 10.05 | 10.6569 | 9.728 | 10.41 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":10.05,"close":10.41,"high":10.6569,"low":9.728,"value":null,"volume":null,"begin":"2018-12-29 00:00:00","end":"2018-12-29 23:59:59"} |
| 2021-02-20 | Saturday | 2021-02-20 23:59:59 | 11.1651 | 11.692 | 11.1651 | 11.4701 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":11.1651,"close":11.4701,"high":11.692,"low":11.1651,"value":null,"volume":null,"begin":"2021-02-20 00:00:00","end":"2021-02-20 23:59:59"} |
| 2024-04-27 | Saturday | 2024-04-27 23:59:59 | 12.574 | 12.702 | 12.5375 | 12.7 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":12.574,"close":12.7,"high":12.702,"low":12.5375,"value":null,"volume":null,"begin":"2024-04-27 00:00:00","end":"2024-04-27 23:59:59"} |
| 2024-11-02 | Saturday | 2024-11-02 23:59:59 | 13.66 | 13.7065 | 13.6165 | 13.668 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":13.66,"close":13.668,"high":13.7065,"low":13.6165,"value":null,"volume":null,"begin":"2024-11-02 00:00:00","end":"2024-11-02 23:59:59"} |
| 2024-12-28 | Saturday | 2024-12-28 23:59:59 | 13.4435 | 13.6995 | 13.335 | 13.6735 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":13.4435,"close":13.6735,"high":13.6995,"low":13.335,"value":null,"volume":null,"begin":"2024-12-28 00:00:00","end":"2024-12-28 23:59:59"} |
| 2025-11-01 | Saturday | 2025-11-01 23:59:59 | 11.25 | 11.32 | 11.196 | 11.3 | OFFICIAL_WORKING_SATURDAY_REGULAR_SESSION | MOEX officially designated 2025-11-01 a working Saturday with normal trading on all markets; this is not an additional weekend session. | 2025-11-01 | no symbol/secid/session identity fields | {"open":11.25,"close":11.3,"high":11.32,"low":11.196,"value":null,"volume":null,"begin":"2025-11-01 00:00:00","end":"2025-11-01 23:59:59"} |

### IMOEX: 60 rows
| Event date | Weekday | Candle end | Open | High | Low | Close | Regime | Interpretation | Candidate research date | Payload identity | Full source payload |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1999-01-10 | Sunday | 1999-01-10 23:59:59 | 49.72 | 49.72 | 49.72 | 49.72 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":49.72,"close":49.72,"high":49.72,"low":49.72,"value":0,"volume":0,"begin":"1999-01-10 00:00:00","end":"1999-01-10 23:59:59"} |
| 2000-05-06 | Saturday | 2000-05-06 23:59:59 | 254.45 | 254.45 | 254.45 | 254.45 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":254.45,"close":254.45,"high":254.45,"low":254.45,"value":0,"volume":0,"begin":"2000-05-06 00:00:00","end":"2000-05-06 23:59:59"} |
| 2000-11-04 | Saturday | 2000-11-04 23:59:59 | 191.07 | 191.07 | 191.07 | 191.07 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":191.07,"close":191.07,"high":191.07,"low":191.07,"value":0,"volume":0,"begin":"2000-11-04 00:00:00","end":"2000-11-04 23:59:59"} |
| 2000-12-09 | Saturday | 2000-12-09 23:59:59 | 157.76 | 157.76 | 157.76 | 157.76 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":157.76,"close":157.76,"high":157.76,"low":157.76,"value":0,"volume":0,"begin":"2000-12-09 00:00:00","end":"2000-12-09 23:59:59"} |
| 2001-03-11 | Sunday | 2001-03-11 23:59:59 | 171.16 | 171.16 | 171.16 | 171.16 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":171.16,"close":171.16,"high":171.16,"low":171.16,"value":0,"volume":0,"begin":"2001-03-11 00:00:00","end":"2001-03-11 23:59:59"} |
| 2001-04-28 | Saturday | 2001-04-28 23:59:59 | 178.29 | 178.29 | 178.29 | 178.29 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":178.29,"close":178.29,"high":178.29,"low":178.29,"value":0,"volume":0,"begin":"2001-04-28 00:00:00","end":"2001-04-28 23:59:59"} |
| 2001-06-09 | Saturday | 2001-06-09 23:59:59 | 215.75 | 215.75 | 215.75 | 215.75 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":215.75,"close":215.75,"high":215.75,"low":215.75,"value":0,"volume":0,"begin":"2001-06-09 00:00:00","end":"2001-06-09 23:59:59"} |
| 2001-12-29 | Saturday | 2001-12-29 23:59:59 | 237.63 | 237.63 | 237.63 | 237.63 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":237.63,"close":237.63,"high":237.63,"low":237.63,"value":0,"volume":0,"begin":"2001-12-29 00:00:00","end":"2001-12-29 23:59:59"} |
| 2002-04-27 | Saturday | 2002-04-27 23:59:59 | 344.2 | 344.2 | 344.2 | 344.2 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":344.2,"close":344.2,"high":344.2,"low":344.2,"value":0,"volume":0,"begin":"2002-04-27 00:00:00","end":"2002-04-27 23:59:59"} |
| 2002-05-18 | Saturday | 2002-05-18 23:59:59 | 352.7 | 352.7 | 352.7 | 352.7 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":352.7,"close":352.7,"high":352.7,"low":352.7,"value":0,"volume":0,"begin":"2002-05-18 00:00:00","end":"2002-05-18 23:59:59"} |
| 2002-11-10 | Sunday | 2002-11-10 23:59:59 | 300.07 | 300.07 | 300.07 | 300.07 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":300.07,"close":300.07,"high":300.07,"low":300.07,"value":0,"volume":0,"begin":"2002-11-10 00:00:00","end":"2002-11-10 23:59:59"} |
| 2002-12-15 | Sunday | 2002-12-15 23:59:59 | 305.62 | 306.4866 | 301.4459 | 306.4364 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":305.62,"close":306.4364,"high":306.4866,"low":301.4459,"value":1788512408.1,"volume":0,"begin":"2002-12-15 00:00:00","end":"2002-12-15 23:59:59"} |
| 2003-01-04 | Saturday | 2003-01-04 23:59:59 | 320.9204 | 321.808 | 318.8298 | 320.9204 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":320.9204,"close":320.9204,"high":321.808,"low":318.8298,"value":1071320928.04,"volume":0,"begin":"2003-01-04 00:00:00","end":"2003-01-04 23:59:59"} |
| 2003-01-05 | Sunday | 2003-01-05 23:59:59 | 319.5329 | 320.9212 | 319.2903 | 319.5329 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":319.5329,"close":319.5329,"high":320.9212,"low":319.2903,"value":947571752.11,"volume":0,"begin":"2003-01-05 00:00:00","end":"2003-01-05 23:59:59"} |
| 2003-06-21 | Saturday | 2003-06-21 23:59:59 | 443.57 | 448.72 | 443.57 | 447.04 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":443.57,"close":447.04,"high":448.72,"low":443.57,"value":6311544791.27,"volume":0,"begin":"2003-06-21 00:00:00","end":"2003-06-21 23:59:59"} |
| 2005-03-05 | Saturday | 2005-03-05 23:59:59 | 622.31 | 626.32 | 622.31 | 625.87 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":622.31,"close":625.87,"high":626.32,"low":622.31,"value":2558575403.83,"volume":0,"begin":"2005-03-05 00:00:00","end":"2005-03-05 23:59:59"} |
| 2005-05-14 | Saturday | 2005-05-14 23:59:59 | 580.05 | 580.5 | 577.91 | 578.76 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":580.05,"close":578.76,"high":580.5,"low":577.91,"value":1083943455.24,"volume":0,"begin":"2005-05-14 00:00:00","end":"2005-05-14 23:59:59"} |
| 2006-02-26 | Sunday | 2006-02-26 23:59:59 | 1348.67 | 1401.94 | 1348.67 | 1399.08 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1348.67,"close":1399.08,"high":1401.94,"low":1348.67,"value":32072167758.84,"volume":0,"begin":"2006-02-26 00:00:00","end":"2006-02-26 23:59:59"} |
| 2006-05-06 | Saturday | 2006-05-06 23:59:59 | 1562.05 | 1585.57 | 1562.02 | 1585.04 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1562.05,"close":1585.04,"high":1585.57,"low":1562.02,"value":23904433933.37,"volume":0,"begin":"2006-05-06 00:00:00","end":"2006-05-06 23:59:59"} |
| 2007-04-28 | Saturday | 2007-04-28 23:59:59 | 1678.26 | 1697.46 | 1678.06 | 1697.28 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1678.26,"close":1697.28,"high":1697.46,"low":1678.06,"value":19998739632.13,"volume":0,"begin":"2007-04-28 00:00:00","end":"2007-04-28 23:59:59"} |
| 2007-06-09 | Saturday | 2007-06-09 23:59:59 | 1587.66 | 1600.0 | 1586.02 | 1594.1 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1587.66,"close":1594.1,"high":1600,"low":1586.02,"value":24055009035.85,"volume":0,"begin":"2007-06-09 00:00:00","end":"2007-06-09 23:59:59"} |
| 2008-05-04 | Sunday | 2008-05-04 23:59:59 | 1667.35 | 1696.62 | 1667.35 | 1694.37 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1667.35,"close":1694.37,"high":1696.62,"low":1667.35,"value":23049436947.98,"volume":0,"begin":"2008-05-04 00:00:00","end":"2008-05-04 23:59:59"} |
| 2008-06-07 | Saturday | 2008-06-07 23:59:59 | 1852.39 | 1852.4 | 1810.6 | 1812.59 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1852.39,"close":1812.59,"high":1852.4,"low":1810.6,"value":30857748973.91,"volume":0,"begin":"2008-06-07 00:00:00","end":"2008-06-07 23:59:59"} |
| 2008-11-01 | Saturday | 2008-11-01 23:59:59 | 731.97 | 797.46 | 731.96 | 766.92 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":731.97,"close":766.92,"high":797.46,"low":731.96,"value":13703596247.66,"volume":0,"begin":"2008-11-01 00:00:00","end":"2008-11-01 23:59:59"} |
| 2009-01-11 | Sunday | 2009-01-11 23:59:59 | 619.53 | 642.05 | 619.53 | 635.4 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":619.53,"close":635.4,"high":642.05,"low":619.53,"value":8450844743.89,"volume":0,"begin":"2009-01-11 00:00:00","end":"2009-01-11 23:59:59"} |
| 2010-02-27 | Saturday | 2010-02-27 23:59:59 | 1323.72 | 1333.55 | 1322.34 | 1332.64 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1323.72,"close":1332.64,"high":1333.55,"low":1322.34,"value":12464064955,"volume":0,"begin":"2010-02-27 00:00:00","end":"2010-02-27 23:59:59"} |
| 2010-11-13 | Saturday | 2010-11-13 23:59:59 | 1548.96 | 1548.96 | 1533.69 | 1541.1 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1548.96,"close":1541.1,"high":1548.96,"low":1533.69,"value":10553899372,"volume":0,"begin":"2010-11-13 00:00:00","end":"2010-11-13 23:59:59"} |
| 2011-03-05 | Saturday | 2011-03-05 23:59:59 | 1764.96 | 1781.26 | 1763.3 | 1780.62 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1764.96,"close":1780.62,"high":1781.26,"low":1763.3,"value":15080022925,"volume":0,"begin":"2011-03-05 00:00:00","end":"2011-03-05 23:59:59"} |
| 2012-03-11 | Sunday | 2012-03-11 23:59:59 | 1572.74 | 1608.61 | 1569.74 | 1606.33 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1572.74,"close":1606.33,"high":1608.61,"low":1569.74,"value":18758906881,"volume":0,"begin":"2012-03-11 00:00:00","end":"2012-03-11 23:59:59"} |
| 2012-04-28 | Saturday | 2012-04-28 23:59:59 | 1469.65 | 1474.35 | 1468.36 | 1473.5 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1469.65,"close":1473.5,"high":1474.35,"low":1468.36,"value":6788417446,"volume":0,"begin":"2012-04-28 00:00:00","end":"2012-04-28 23:59:59"} |
| 2012-05-05 | Saturday | 2012-05-05 23:59:59 | 1391.14 | 1392.55 | 1381.25 | 1386.41 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1391.14,"close":1386.41,"high":1392.55,"low":1381.25,"value":9224151807,"volume":0,"begin":"2012-05-05 00:00:00","end":"2012-05-05 23:59:59"} |
| 2012-05-12 | Saturday | 2012-05-12 23:59:59 | 1392.0 | 1392.82 | 1372.82 | 1385.81 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1392,"close":1385.81,"high":1392.82,"low":1372.82,"value":8475797461,"volume":0,"begin":"2012-05-12 00:00:00","end":"2012-05-12 23:59:59"} |
| 2012-06-09 | Saturday | 2012-06-09 23:59:59 | 1332.92 | 1341.33 | 1332.92 | 1338.07 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1332.92,"close":1338.07,"high":1341.33,"low":1332.92,"value":7978542999,"volume":0,"begin":"2012-06-09 00:00:00","end":"2012-06-09 23:59:59"} |
| 2016-02-20 | Saturday | 2016-02-20 23:59:59 | 1793.68 | 1798.77 | 1786.92 | 1790.15 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":1793.68,"close":1790.15,"high":1798.77,"low":1786.92,"value":5664688455,"volume":0,"begin":"2016-02-20 00:00:00","end":"2016-02-20 23:59:59"} |
| 2018-04-28 | Saturday | 2018-04-28 23:59:59 | 2300.85 | 2300.85 | 2288.23 | 2297.3 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":2300.85,"close":2297.3,"high":2300.85,"low":2288.23,"value":6207773410.3,"volume":0,"begin":"2018-04-28 00:00:00","end":"2018-04-28 23:59:59"} |
| 2018-06-09 | Saturday | 2018-06-09 23:59:59 | 2268.99 | 2284.13 | 2268.99 | 2281.51 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":2268.99,"close":2281.51,"high":2284.13,"low":2268.99,"value":3836924404.85,"volume":0,"begin":"2018-06-09 00:00:00","end":"2018-06-09 23:59:59"} |
| 2018-12-29 | Saturday | 2018-12-29 23:59:59 | 2359.38 | 2370.0 | 2357.1 | 2369.33 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":2359.38,"close":2369.33,"high":2370,"low":2357.1,"value":5558291495.72,"volume":0,"begin":"2018-12-29 00:00:00","end":"2018-12-29 23:59:59"} |
| 2021-02-20 | Saturday | 2021-02-20 23:59:59 | 3454.43 | 3455.13 | 3435.42 | 3446.32 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":3454.43,"close":3446.32,"high":3455.13,"low":3435.42,"value":25142822290.55,"volume":0,"begin":"2021-02-20 00:00:00","end":"2021-02-20 23:59:59"} |
| 2024-04-27 | Saturday | 2024-04-27 23:59:59 | 3453.63 | 3467.23 | 3453.4 | 3465.85 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":3453.63,"close":3465.85,"high":3467.23,"low":3453.4,"value":49604766719.62,"volume":0,"begin":"2024-04-27 00:00:00","end":"2024-04-27 23:59:59"} |
| 2024-11-02 | Saturday | 2024-11-02 23:59:59 | 2579.11 | 2603.1 | 2579.11 | 2594.38 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":2579.11,"close":2594.38,"high":2603.1,"low":2579.11,"value":35242560105.29,"volume":0,"begin":"2024-11-02 00:00:00","end":"2024-11-02 23:59:59"} |
| 2024-12-28 | Saturday | 2024-12-28 23:59:59 | 2763.48 | 2798.49 | 2763.48 | 2786.67 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":2763.48,"close":2786.67,"high":2798.49,"low":2763.48,"value":78817484706.07,"volume":0,"begin":"2024-12-28 00:00:00","end":"2024-12-28 23:59:59"} |
| 2025-11-01 | Saturday | 2025-11-01 23:59:59 | 2524.01 | 2534.73 | 2520.57 | 2532.66 | OFFICIAL_WORKING_SATURDAY_REGULAR_SESSION | MOEX officially designated 2025-11-01 a working Saturday with normal trading on all markets. The stored IMOEX close 2532.66 independently matches the Bank of Russia daily index table; classify as the regular official IMOEX session, not IMOEX2. | 2025-11-01 | no symbol/secid/session identity fields | {"open":2524.01,"close":2532.66,"high":2534.73,"low":2520.57,"value":12293466422.52,"volume":0,"begin":"2025-11-01 00:00:00","end":"2025-11-01 23:59:59"} |
| 2026-09-26 | Saturday | 2026-09-26 23:59:58 | 2276.94 | 2279.38 | 2273.99 | 2279.01 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-09-28 | no symbol/secid/session identity fields | {"open":2276.94,"close":2279.01,"high":2279.38,"low":2273.99,"value":3885399415.41,"volume":0,"begin":"2026-09-26 00:00:00","end":"2026-09-26 23:59:58"} |
| 2026-09-27 | Sunday | 2026-09-27 23:59:58 | 2280.1 | 2281.88 | 2278.82 | 2279.86 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-09-28 | no symbol/secid/session identity fields | {"open":2280.1,"close":2279.86,"high":2281.88,"low":2278.82,"value":3245131348.44,"volume":0,"begin":"2026-09-27 00:00:00","end":"2026-09-27 23:59:58"} |
| 2026-10-03 | Saturday | 2026-10-03 23:59:58 | 2281.06 | 2291.14 | 2279.48 | 2290.18 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-10-05 | no symbol/secid/session identity fields | {"open":2281.06,"close":2290.18,"high":2291.14,"low":2279.48,"value":5869086602.42,"volume":0,"begin":"2026-10-03 00:00:00","end":"2026-10-03 23:59:58"} |
| 2026-10-04 | Sunday | 2026-10-04 23:59:59 | 2291.36 | 2294.09 | 2283.21 | 2290.02 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-10-05 | no symbol/secid/session identity fields | {"open":2291.36,"close":2290.02,"high":2294.09,"low":2283.21,"value":4455402506.19,"volume":0,"begin":"2026-10-04 00:00:00","end":"2026-10-04 23:59:59"} |
| 2026-10-10 | Saturday | 2026-10-10 23:59:59 | 2409.23 | 2423.79 | 2393.93 | 2405.54 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-10-12 | no symbol/secid/session identity fields | {"open":2409.23,"close":2405.54,"high":2423.79,"low":2393.93,"value":39518560080.77,"volume":0,"begin":"2026-10-10 00:00:00","end":"2026-10-10 23:59:59"} |
| 2026-10-11 | Sunday | 2026-10-11 23:59:59 | 2402.55 | 2416.37 | 2381.64 | 2410.26 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-10-12 | no symbol/secid/session identity fields | {"open":2402.55,"close":2410.26,"high":2416.37,"low":2381.64,"value":34143541547.3,"volume":0,"begin":"2026-10-11 00:00:00","end":"2026-10-11 23:59:59"} |
| 2026-10-17 | Saturday | 2026-10-17 19:31:28 | 2444.81 | 2448.68 | 2442.66 | 2447.66 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-10-19 | no symbol/secid/session identity fields | {"open":2444.81,"close":2447.66,"high":2448.68,"low":2442.66,"value":12232410685.89,"volume":0,"begin":"2026-10-17 00:00:00","end":"2026-10-17 19:31:28"} |
| 2026-10-18 | Sunday | 2026-10-18 19:31:23 | 2441.2 | 2450.79 | 2436.91 | 2450.46 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-10-19 | no symbol/secid/session identity fields | {"open":2441.2,"close":2450.46,"high":2450.79,"low":2436.91,"value":15169293144.88,"volume":0,"begin":"2026-10-18 00:00:00","end":"2026-10-18 19:31:23"} |
| 2026-10-31 | Saturday | 2026-10-31 19:32:03 | 2510.6 | 2513.77 | 2507.96 | 2510.92 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-11-02 | no symbol/secid/session identity fields | {"open":2510.6,"close":2510.92,"high":2513.77,"low":2507.96,"value":5422232134.92,"volume":0,"begin":"2026-10-31 00:00:00","end":"2026-10-31 19:32:03"} |
| 2026-11-01 | Sunday | 2026-11-01 19:31:18 | 2508.6 | 2516.04 | 2506.71 | 2515.89 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-11-02 | no symbol/secid/session identity fields | {"open":2508.6,"close":2515.89,"high":2516.04,"low":2506.71,"value":4527535840.53,"volume":0,"begin":"2026-11-01 00:00:00","end":"2026-11-01 19:31:18"} |
| 2026-11-07 | Saturday | 2026-11-07 19:31:18 | 2480.33 | 2484.56 | 2478.33 | 2482.7 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-11-09 | no symbol/secid/session identity fields | {"open":2480.33,"close":2482.7,"high":2484.56,"low":2478.33,"value":8180071928.16,"volume":0,"begin":"2026-11-07 00:00:00","end":"2026-11-07 19:31:18"} |
| 2026-11-08 | Sunday | 2026-11-08 19:32:18 | 2483.45 | 2487.26 | 2483.1 | 2487.01 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-11-09 | no symbol/secid/session identity fields | {"open":2483.45,"close":2487.01,"high":2487.26,"low":2483.1,"value":5424349236.64,"volume":0,"begin":"2026-11-08 00:00:00","end":"2026-11-08 19:32:18"} |
| 2026-11-14 | Saturday | 2026-11-14 19:32:33 | 2515.32 | 2515.67 | 2511.36 | 2514.85 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-11-16 | no symbol/secid/session identity fields | {"open":2515.32,"close":2514.85,"high":2515.67,"low":2511.36,"value":4080861196.72,"volume":0,"begin":"2026-11-14 00:00:00","end":"2026-11-14 19:32:33"} |
| 2026-11-15 | Sunday | 2026-11-15 19:31:54 | 2515.94 | 2516.55 | 2508.59 | 2509.67 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-11-16 | no symbol/secid/session identity fields | {"open":2515.94,"close":2509.67,"high":2516.55,"low":2508.59,"value":4188904887.06,"volume":0,"begin":"2026-11-15 00:00:00","end":"2026-11-15 19:31:54"} |
| 2026-11-21 | Saturday | 2026-11-21 19:32:59 | 2355.51 | 2355.51 | 2309.32 | 2326.05 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-11-23 | no symbol/secid/session identity fields | {"open":2355.51,"close":2326.05,"high":2355.51,"low":2309.32,"value":20476763967.68,"volume":0,"begin":"2026-11-21 00:00:00","end":"2026-11-21 19:32:59"} |
| 2026-11-22 | Sunday | 2026-11-22 19:32:48 | 2328.84 | 2356.03 | 2326.86 | 2351.54 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | 2026-11-23 | no symbol/secid/session identity fields | {"open":2328.84,"close":2351.54,"high":2356.03,"low":2326.86,"value":12024172588.4,"volume":0,"begin":"2026-11-22 00:00:00","end":"2026-11-22 19:32:48"} |
| 2026-12-05 | Saturday | 2026-12-05 19:31:09 | 2278.98 | 2283.49 | 2274.45 | 2275.51 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | UNRESOLVED | no symbol/secid/session identity fields | {"open":2278.98,"close":2275.51,"high":2283.49,"low":2274.45,"value":5171262997.42,"volume":0,"begin":"2026-12-05 00:00:00","end":"2026-12-05 19:31:09"} |
| 2026-12-06 | Sunday | 2026-12-06 19:31:29 | 2275.95 | 2276.47 | 2269.21 | 2272.08 | ALL_SESSION_INDEX_EVENT_MAP_FORWARD | MOEX all-session index calculation regime. Keep the event date and map to the first following observed weekday IMOEX row as a candidate research date. | UNRESOLVED | no symbol/secid/session identity fields | {"open":2275.95,"close":2272.08,"high":2276.47,"low":2269.21,"value":2682362876.13,"volume":0,"begin":"2026-12-06 00:00:00","end":"2026-12-06 19:31:29"} |

### RGBI: 82 rows
| Event date | Weekday | Candle end | Open | High | Low | Close | Regime | Interpretation | Candidate research date | Payload identity | Full source payload |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2003-01-04 | Saturday | 2003-01-04 23:59:59 | 100.16 | 100.16 | 100.16 | 100.16 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":100.16,"close":100.16,"high":100.16,"low":100.16,"value":0,"volume":0,"begin":"2003-01-04 00:00:00","end":"2003-01-04 23:59:59"} |
| 2003-01-05 | Sunday | 2003-01-05 23:59:59 | 100.88 | 100.88 | 100.88 | 100.88 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":100.88,"close":100.88,"high":100.88,"low":100.88,"value":0,"volume":0,"begin":"2003-01-05 00:00:00","end":"2003-01-05 23:59:59"} |
| 2003-06-21 | Saturday | 2003-06-21 23:59:59 | 117.34 | 117.34 | 117.34 | 117.34 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":117.34,"close":117.34,"high":117.34,"low":117.34,"value":0,"volume":0,"begin":"2003-06-21 00:00:00","end":"2003-06-21 23:59:59"} |
| 2005-03-05 | Saturday | 2005-03-05 23:59:59 | 113.42 | 113.42 | 113.42 | 113.42 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":113.42,"close":113.42,"high":113.42,"low":113.42,"value":50402135,"volume":0,"begin":"2005-03-05 00:00:00","end":"2005-03-05 23:59:59"} |
| 2005-05-14 | Saturday | 2005-05-14 23:59:59 | 112.81 | 112.84 | 112.78 | 112.79 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":112.81,"close":112.79,"high":112.84,"low":112.78,"value":173776431.9,"volume":0,"begin":"2005-05-14 00:00:00","end":"2005-05-14 23:59:59"} |
| 2006-02-26 | Sunday | 2006-02-26 23:59:59 | 117.56 | 117.56 | 117.32 | 117.41 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":117.56,"close":117.41,"high":117.56,"low":117.32,"value":798974402.7,"volume":0,"begin":"2006-02-26 00:00:00","end":"2006-02-26 23:59:59"} |
| 2006-05-06 | Saturday | 2006-05-06 23:59:59 | 116.3 | 116.42 | 116.19 | 116.42 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":116.3,"close":116.42,"high":116.42,"low":116.19,"value":396410528.89,"volume":0,"begin":"2006-05-06 00:00:00","end":"2006-05-06 23:59:59"} |
| 2007-04-28 | Saturday | 2007-04-28 23:59:59 | 117.12 | 117.16 | 117.11 | 117.16 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":117.12,"close":117.16,"high":117.16,"low":117.11,"value":499463932,"volume":0,"begin":"2007-04-28 00:00:00","end":"2007-04-28 23:59:59"} |
| 2007-06-09 | Saturday | 2007-06-09 23:59:59 | 117.13 | 117.37 | 117.13 | 117.37 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":117.13,"close":117.37,"high":117.37,"low":117.13,"value":276296831.57,"volume":0,"begin":"2007-06-09 00:00:00","end":"2007-06-09 23:59:59"} |
| 2008-05-04 | Sunday | 2008-05-04 23:59:59 | 113.78 | 113.79 | 113.69 | 113.69 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":113.78,"close":113.69,"high":113.79,"low":113.69,"value":227907504.8,"volume":0,"begin":"2008-05-04 00:00:00","end":"2008-05-04 23:59:59"} |
| 2008-06-07 | Saturday | 2008-06-07 23:59:59 | 113.97 | 114.03 | 113.97 | 113.97 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":113.97,"close":113.97,"high":114.03,"low":113.97,"value":305555039.6,"volume":0,"begin":"2008-06-07 00:00:00","end":"2008-06-07 23:59:59"} |
| 2008-11-01 | Saturday | 2008-11-01 23:59:59 | 103.37 | 103.39 | 103.29 | 103.35 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":103.37,"close":103.35,"high":103.39,"low":103.29,"value":3693595.82,"volume":0,"begin":"2008-11-01 00:00:00","end":"2008-11-01 23:59:59"} |
| 2009-01-11 | Sunday | 2009-01-11 23:59:59 | 102.21 | 102.21 | 102.21 | 102.21 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":102.21,"close":102.21,"high":102.21,"low":102.21,"value":0,"volume":0,"begin":"2009-01-11 00:00:00","end":"2009-01-11 23:59:59"} |
| 2010-02-27 | Saturday | 2010-02-27 23:59:59 | 131.57 | 131.57 | 131.48 | 131.62 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":131.57,"close":131.62,"high":131.57,"low":131.48,"value":735709105.7,"volume":0,"begin":"2010-02-27 00:00:00","end":"2010-02-27 23:59:59"} |
| 2010-11-13 | Saturday | 2010-11-13 19:00:05 | 132.26 | 132.26 | 132.0 | 132.0 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":132.26,"close":132,"high":132.26,"low":132,"value":707556355,"volume":0,"begin":"2010-11-13 00:00:00","end":"2010-11-13 19:00:05"} |
| 2011-03-05 | Saturday | 2011-03-05 19:00:05 | 131.01 | 131.06 | 131.01 | 131.06 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":131.01,"close":131.06,"high":131.06,"low":131.01,"value":180412480,"volume":0,"begin":"2011-03-05 00:00:00","end":"2011-03-05 19:00:05"} |
| 2012-03-11 | Sunday | 2012-03-11 23:59:59 | 131.57 | 131.71 | 131.57 | 131.71 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":131.57,"close":131.71,"high":131.71,"low":131.57,"value":81536797,"volume":0,"begin":"2012-03-11 00:00:00","end":"2012-03-11 23:59:59"} |
| 2012-04-28 | Saturday | 2012-04-28 23:59:59 | 131.55 | 131.71 | 131.55 | 131.59 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":131.55,"close":131.59,"high":131.71,"low":131.55,"value":884265976,"volume":0,"begin":"2012-04-28 00:00:00","end":"2012-04-28 23:59:59"} |
| 2012-05-05 | Saturday | 2012-05-05 23:59:59 | 131.54 | 131.54 | 131.32 | 131.33 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":131.54,"close":131.33,"high":131.54,"low":131.32,"value":274934025,"volume":0,"begin":"2012-05-05 00:00:00","end":"2012-05-05 23:59:59"} |
| 2012-05-12 | Saturday | 2012-05-12 23:59:59 | 131.16 | 131.32 | 131.12 | 131.14 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":131.16,"close":131.14,"high":131.32,"low":131.12,"value":59513403,"volume":0,"begin":"2012-05-12 00:00:00","end":"2012-05-12 23:59:59"} |
| 2012-06-09 | Saturday | 2012-06-09 23:59:59 | 128.82 | 128.91 | 128.82 | 128.9 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":128.82,"close":128.9,"high":128.91,"low":128.82,"value":23060305,"volume":0,"begin":"2012-06-09 00:00:00","end":"2012-06-09 23:59:59"} |
| 2016-02-20 | Saturday | 2016-02-20 23:59:59 | 125.35 | 125.44 | 125.07 | 125.39 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":125.35,"close":125.39,"high":125.44,"low":125.07,"value":40391554,"volume":0,"begin":"2016-02-20 00:00:00","end":"2016-02-20 23:59:59"} |
| 2018-04-28 | Saturday | 2018-04-28 23:59:59 | 143.05 | 143.33 | 143.02 | 143.14 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":143.05,"close":143.14,"high":143.33,"low":143.02,"value":2678701075.82,"volume":0,"begin":"2018-04-28 00:00:00","end":"2018-04-28 23:59:59"} |
| 2018-06-09 | Saturday | 2018-06-09 23:59:59 | 141.67 | 141.67 | 141.5 | 141.67 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":141.67,"close":141.67,"high":141.67,"low":141.5,"value":606303050.82,"volume":0,"begin":"2018-06-09 00:00:00","end":"2018-06-09 23:59:59"} |
| 2018-12-29 | Saturday | 2018-12-29 23:59:59 | 134.18 | 134.39 | 134.18 | 134.31 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":134.18,"close":134.31,"high":134.39,"low":134.18,"value":815556993.06,"volume":0,"begin":"2018-12-29 00:00:00","end":"2018-12-29 23:59:59"} |
| 2021-02-20 | Saturday | 2021-02-20 23:59:59 | 148.4 | 148.65 | 148.32 | 148.4 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":148.4,"close":148.4,"high":148.65,"low":148.32,"value":618144019.89,"volume":0,"begin":"2021-02-20 00:00:00","end":"2021-02-20 23:59:59"} |
| 2024-04-27 | Saturday | 2024-04-27 23:59:59 | 113.94 | 113.96 | 113.76 | 113.81 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":113.94,"close":113.81,"high":113.96,"low":113.76,"value":2874873283.8,"volume":0,"begin":"2024-04-27 00:00:00","end":"2024-04-27 23:59:59"} |
| 2024-11-02 | Saturday | 2024-11-02 23:59:59 | 96.68 | 96.68 | 96.54 | 96.56 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":96.68,"close":96.56,"high":96.68,"low":96.54,"value":2255852252.91,"volume":0,"begin":"2024-11-02 00:00:00","end":"2024-11-02 23:59:59"} |
| 2024-12-28 | Saturday | 2024-12-28 23:59:59 | 106.57 | 106.78 | 106.57 | 106.71 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":106.57,"close":106.71,"high":106.78,"low":106.57,"value":24843617922.56,"volume":0,"begin":"2024-12-28 00:00:00","end":"2024-12-28 23:59:59"} |
| 2025-11-01 | Saturday | 2025-11-01 23:59:59 | 115.64 | 115.66 | 115.56 | 115.61 | OFFICIAL_WORKING_SATURDAY_REGULAR_SESSION | MOEX officially designated 2025-11-01 a working Saturday with normal trading on all markets; this is not an additional weekend session. | 2025-11-01 | no symbol/secid/session identity fields | {"open":115.64,"close":115.61,"high":115.66,"low":115.56,"value":3540667224.55,"volume":0,"begin":"2025-11-01 00:00:00","end":"2025-11-01 23:59:59"} |
| 2026-04-25 | Saturday | 2026-04-25 23:59:56 | 119.79 | 119.81 | 119.69 | 119.71 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":119.79,"close":119.71,"high":119.81,"low":119.69,"value":897678009.43,"volume":0,"begin":"2026-04-25 00:00:00","end":"2026-04-25 23:59:56"} |
| 2026-04-26 | Sunday | 2026-04-26 23:59:57 | 120.08 | 120.08 | 119.94 | 119.94 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":120.08,"close":119.94,"high":120.08,"low":119.94,"value":790254386.67,"volume":0,"begin":"2026-04-26 00:00:00","end":"2026-04-26 23:59:57"} |
| 2026-05-02 | Saturday | 2026-05-02 23:59:57 | 119.96 | 119.96 | 119.9 | 119.92 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":119.96,"close":119.92,"high":119.96,"low":119.9,"value":601339152.43,"volume":0,"begin":"2026-05-02 00:00:00","end":"2026-05-02 23:59:57"} |
| 2026-05-03 | Sunday | 2026-05-03 23:59:59 | 120.01 | 120.02 | 119.93 | 119.93 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":120.01,"close":119.93,"high":120.02,"low":119.93,"value":564642574.69,"volume":0,"begin":"2026-05-03 00:00:00","end":"2026-05-03 23:59:59"} |
| 2026-05-16 | Saturday | 2026-05-16 23:59:57 | 119.56 | 119.56 | 119.47 | 119.52 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":119.56,"close":119.52,"high":119.56,"low":119.47,"value":554048832.65,"volume":0,"begin":"2026-05-16 00:00:00","end":"2026-05-16 23:59:57"} |
| 2026-05-17 | Sunday | 2026-05-17 23:59:57 | 119.57 | 119.58 | 119.53 | 119.53 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":119.57,"close":119.53,"high":119.58,"low":119.53,"value":410701212.59,"volume":0,"begin":"2026-05-17 00:00:00","end":"2026-05-17 23:59:57"} |
| 2026-05-23 | Saturday | 2026-05-23 23:59:57 | 119.3 | 119.3 | 119.27 | 119.29 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":119.3,"close":119.29,"high":119.3,"low":119.27,"value":465355338.99,"volume":0,"begin":"2026-05-23 00:00:00","end":"2026-05-23 23:59:57"} |
| 2026-05-24 | Sunday | 2026-05-24 23:59:57 | 119.41 | 119.43 | 119.3 | 119.3 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":119.41,"close":119.3,"high":119.43,"low":119.3,"value":316895219.95,"volume":0,"begin":"2026-05-24 00:00:00","end":"2026-05-24 23:59:57"} |
| 2026-05-30 | Saturday | 2026-05-30 23:59:57 | 118.96 | 118.96 | 118.9 | 118.92 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":118.96,"close":118.92,"high":118.96,"low":118.9,"value":492023658.39,"volume":0,"begin":"2026-05-30 00:00:00","end":"2026-05-30 23:59:57"} |
| 2026-05-31 | Sunday | 2026-05-31 23:59:57 | 118.98 | 118.99 | 118.95 | 118.96 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":118.98,"close":118.96,"high":118.99,"low":118.95,"value":435266231.43,"volume":0,"begin":"2026-05-31 00:00:00","end":"2026-05-31 23:59:57"} |
| 2026-06-06 | Saturday | 2026-06-06 23:59:59 | 119.23 | 119.23 | 119.18 | 119.19 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":119.23,"close":119.19,"high":119.23,"low":119.18,"value":487016791.48,"volume":0,"begin":"2026-06-06 00:00:00","end":"2026-06-06 23:59:59"} |
| 2026-06-07 | Sunday | 2026-06-07 23:59:57 | 119.23 | 119.23 | 119.18 | 119.2 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":119.23,"close":119.2,"high":119.23,"low":119.18,"value":478426279.57,"volume":0,"begin":"2026-06-07 00:00:00","end":"2026-06-07 23:59:57"} |
| 2026-06-13 | Saturday | 2026-06-13 23:59:59 | 118.57 | 118.59 | 118.55 | 118.56 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":118.57,"close":118.56,"high":118.59,"low":118.55,"value":594377274.15,"volume":0,"begin":"2026-06-13 00:00:00","end":"2026-06-13 23:59:59"} |
| 2026-06-14 | Sunday | 2026-06-14 23:59:57 | 118.59 | 118.59 | 118.54 | 118.56 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":118.59,"close":118.56,"high":118.59,"low":118.54,"value":528579077.23,"volume":0,"begin":"2026-06-14 00:00:00","end":"2026-06-14 23:59:57"} |
| 2026-06-27 | Saturday | 2026-06-27 23:59:57 | 114.1 | 114.12 | 114.04 | 114.07 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":114.1,"close":114.07,"high":114.12,"low":114.04,"value":892232852.86,"volume":0,"begin":"2026-06-27 00:00:00","end":"2026-06-27 23:59:57"} |
| 2026-06-28 | Sunday | 2026-06-28 23:59:59 | 114.08 | 114.21 | 114.05 | 114.05 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":114.08,"close":114.05,"high":114.21,"low":114.05,"value":784210704.07,"volume":0,"begin":"2026-06-28 00:00:00","end":"2026-06-28 23:59:59"} |
| 2026-07-04 | Saturday | 2026-07-04 23:59:59 | 112.2 | 112.21 | 112.08 | 112.08 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":112.2,"close":112.08,"high":112.21,"low":112.08,"value":660390987.92,"volume":0,"begin":"2026-07-04 00:00:00","end":"2026-07-04 23:59:59"} |
| 2026-07-05 | Sunday | 2026-07-05 23:59:57 | 112.11 | 112.22 | 112.11 | 112.16 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":112.11,"close":112.16,"high":112.22,"low":112.11,"value":651094227.38,"volume":0,"begin":"2026-07-05 00:00:00","end":"2026-07-05 23:59:57"} |
| 2026-07-11 | Saturday | 2026-07-11 23:59:57 | 113.44 | 113.45 | 113.22 | 113.22 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":113.44,"close":113.22,"high":113.45,"low":113.22,"value":427068767.45,"volume":0,"begin":"2026-07-11 00:00:00","end":"2026-07-11 23:59:57"} |
| 2026-07-12 | Sunday | 2026-07-12 23:59:57 | 113.3 | 113.3 | 113.21 | 113.23 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":113.3,"close":113.23,"high":113.3,"low":113.21,"value":289151188.52,"volume":0,"begin":"2026-07-12 00:00:00","end":"2026-07-12 23:59:57"} |
| 2026-07-18 | Saturday | 2026-07-18 23:59:59 | 110.79 | 110.79 | 110.55 | 110.57 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":110.79,"close":110.57,"high":110.79,"low":110.55,"value":659300045.18,"volume":0,"begin":"2026-07-18 00:00:00","end":"2026-07-18 23:59:59"} |
| 2026-07-19 | Sunday | 2026-07-19 23:59:57 | 110.67 | 110.73 | 110.65 | 110.7 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":110.67,"close":110.7,"high":110.73,"low":110.65,"value":431719551.6,"volume":0,"begin":"2026-07-19 00:00:00","end":"2026-07-19 23:59:57"} |
| 2026-07-25 | Saturday | 2026-07-25 23:59:59 | 114.96 | 115.0 | 114.83 | 115.0 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":114.96,"close":115,"high":115,"low":114.83,"value":849419224.28,"volume":0,"begin":"2026-07-25 00:00:00","end":"2026-07-25 23:59:59"} |
| 2026-07-26 | Sunday | 2026-07-26 23:59:59 | 115.19 | 115.2 | 115.0 | 115.0 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":115.19,"close":115,"high":115.2,"low":115,"value":565192316.81,"volume":0,"begin":"2026-07-26 00:00:00","end":"2026-07-26 23:59:59"} |
| 2026-08-08 | Saturday | 2026-08-08 23:59:59 | 115.26 | 115.3 | 115.24 | 115.3 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":115.26,"close":115.3,"high":115.3,"low":115.24,"value":334939563.57,"volume":0,"begin":"2026-08-08 00:00:00","end":"2026-08-08 23:59:59"} |
| 2026-08-09 | Sunday | 2026-08-09 23:59:59 | 115.37 | 115.39 | 115.34 | 115.35 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":115.37,"close":115.35,"high":115.39,"low":115.34,"value":303016972.59,"volume":0,"begin":"2026-08-09 00:00:00","end":"2026-08-09 23:59:59"} |
| 2026-08-22 | Saturday | 2026-08-22 23:59:57 | 113.96 | 113.97 | 113.83 | 113.83 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":113.96,"close":113.83,"high":113.97,"low":113.83,"value":551652623.93,"volume":0,"begin":"2026-08-22 00:00:00","end":"2026-08-22 23:59:57"} |
| 2026-08-23 | Sunday | 2026-08-23 23:59:57 | 113.89 | 113.89 | 113.84 | 113.85 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":113.89,"close":113.85,"high":113.89,"low":113.84,"value":246192007.58,"volume":0,"begin":"2026-08-23 00:00:00","end":"2026-08-23 23:59:57"} |
| 2026-08-29 | Saturday | 2026-08-29 23:59:57 | 113.64 | 113.65 | 113.6 | 113.6 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":113.64,"close":113.6,"high":113.65,"low":113.6,"value":356122378.79,"volume":0,"begin":"2026-08-29 00:00:00","end":"2026-08-29 23:59:57"} |
| 2026-08-30 | Sunday | 2026-08-30 23:59:57 | 113.64 | 113.67 | 113.61 | 113.62 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":113.64,"close":113.62,"high":113.67,"low":113.61,"value":263073857.91,"volume":0,"begin":"2026-08-30 00:00:00","end":"2026-08-30 23:59:57"} |
| 2026-09-05 | Saturday | 2026-09-05 23:59:57 | 113.97 | 113.98 | 113.89 | 113.89 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":113.97,"close":113.89,"high":113.98,"low":113.89,"value":409931300.08,"volume":0,"begin":"2026-09-05 00:00:00","end":"2026-09-05 23:59:57"} |
| 2026-09-06 | Sunday | 2026-09-06 23:59:57 | 113.99 | 114.0 | 113.94 | 113.98 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":113.99,"close":113.98,"high":114,"low":113.94,"value":427209351.17,"volume":0,"begin":"2026-09-06 00:00:00","end":"2026-09-06 23:59:57"} |
| 2026-09-19 | Saturday | 2026-09-19 23:59:58 | 112.88 | 112.94 | 112.88 | 112.93 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":112.88,"close":112.93,"high":112.94,"low":112.88,"value":402821743.06,"volume":0,"begin":"2026-09-19 00:00:00","end":"2026-09-19 23:59:58"} |
| 2026-09-20 | Sunday | 2026-09-20 23:59:57 | 112.93 | 112.99 | 112.93 | 112.95 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":112.93,"close":112.95,"high":112.99,"low":112.93,"value":321328037.52,"volume":0,"begin":"2026-09-20 00:00:00","end":"2026-09-20 23:59:57"} |
| 2026-09-26 | Saturday | 2026-09-26 23:59:58 | 112.19 | 112.36 | 112.19 | 112.29 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":112.19,"close":112.29,"high":112.36,"low":112.19,"value":477166143.85,"volume":0,"begin":"2026-09-26 00:00:00","end":"2026-09-26 23:59:58"} |
| 2026-09-27 | Sunday | 2026-09-27 23:59:58 | 112.29 | 112.31 | 112.28 | 112.28 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":112.29,"close":112.28,"high":112.31,"low":112.28,"value":346519583.03,"volume":0,"begin":"2026-09-27 00:00:00","end":"2026-09-27 23:59:58"} |
| 2026-10-03 | Saturday | 2026-10-03 23:59:58 | 111.2 | 111.34 | 111.2 | 111.32 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":111.2,"close":111.32,"high":111.34,"low":111.2,"value":536937675.04,"volume":0,"begin":"2026-10-03 00:00:00","end":"2026-10-03 23:59:58"} |
| 2026-10-04 | Sunday | 2026-10-04 23:59:59 | 111.32 | 111.39 | 111.32 | 111.32 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":111.32,"close":111.32,"high":111.39,"low":111.32,"value":514714219.44,"volume":0,"begin":"2026-10-04 00:00:00","end":"2026-10-04 23:59:59"} |
| 2026-10-10 | Saturday | 2026-10-10 23:59:59 | 110.85 | 111.46 | 110.85 | 111.46 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":110.85,"close":111.46,"high":111.46,"low":110.85,"value":1288661083.88,"volume":0,"begin":"2026-10-10 00:00:00","end":"2026-10-10 23:59:59"} |
| 2026-10-11 | Sunday | 2026-10-11 23:59:59 | 111.46 | 111.6 | 111.46 | 111.52 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":111.46,"close":111.52,"high":111.6,"low":111.46,"value":979566384.42,"volume":0,"begin":"2026-10-11 00:00:00","end":"2026-10-11 23:59:59"} |
| 2026-10-17 | Saturday | 2026-10-17 19:31:28 | 111.66 | 111.8 | 111.66 | 111.77 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":111.66,"close":111.77,"high":111.8,"low":111.66,"value":556600071.36,"volume":0,"begin":"2026-10-17 00:00:00","end":"2026-10-17 19:31:28"} |
| 2026-10-18 | Sunday | 2026-10-18 19:31:23 | 111.77 | 111.86 | 111.77 | 111.83 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":111.77,"close":111.83,"high":111.86,"low":111.77,"value":457472906.16,"volume":0,"begin":"2026-10-18 00:00:00","end":"2026-10-18 19:31:23"} |
| 2026-10-31 | Saturday | 2026-10-31 19:32:03 | 112.41 | 112.51 | 112.41 | 112.48 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":112.41,"close":112.48,"high":112.51,"low":112.41,"value":512597195.1,"volume":0,"begin":"2026-10-31 00:00:00","end":"2026-10-31 19:32:03"} |
| 2026-11-01 | Sunday | 2026-11-01 19:31:18 | 112.48 | 112.58 | 112.48 | 112.57 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":112.48,"close":112.57,"high":112.58,"low":112.48,"value":515021330.72,"volume":0,"begin":"2026-11-01 00:00:00","end":"2026-11-01 19:31:18"} |
| 2026-11-07 | Saturday | 2026-11-07 19:31:18 | 111.92 | 112.1 | 111.92 | 112.1 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":111.92,"close":112.1,"high":112.1,"low":111.92,"value":567381387.4,"volume":0,"begin":"2026-11-07 00:00:00","end":"2026-11-07 19:31:18"} |
| 2026-11-08 | Sunday | 2026-11-08 19:32:18 | 112.1 | 112.18 | 112.1 | 112.14 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":112.1,"close":112.14,"high":112.18,"low":112.1,"value":487757398.91,"volume":0,"begin":"2026-11-08 00:00:00","end":"2026-11-08 19:32:18"} |
| 2026-11-14 | Saturday | 2026-11-14 19:32:33 | 111.96 | 112.08 | 111.96 | 112.06 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":111.96,"close":112.06,"high":112.08,"low":111.96,"value":538668818.55,"volume":0,"begin":"2026-11-14 00:00:00","end":"2026-11-14 19:32:33"} |
| 2026-11-15 | Sunday | 2026-11-15 19:31:54 | 112.06 | 112.12 | 112.06 | 112.07 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":112.06,"close":112.07,"high":112.12,"low":112.06,"value":605612505.52,"volume":0,"begin":"2026-11-15 00:00:00","end":"2026-11-15 19:31:54"} |
| 2026-11-21 | Saturday | 2026-11-21 19:32:59 | 110.88 | 110.96 | 110.86 | 110.87 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":110.88,"close":110.87,"high":110.96,"low":110.86,"value":822308110.48,"volume":0,"begin":"2026-11-21 00:00:00","end":"2026-11-21 19:32:59"} |
| 2026-11-22 | Sunday | 2026-11-22 19:32:48 | 110.87 | 110.97 | 110.87 | 110.92 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":110.87,"close":110.92,"high":110.97,"low":110.87,"value":525440540.34,"volume":0,"begin":"2026-11-22 00:00:00","end":"2026-11-22 19:32:48"} |
| 2026-12-05 | Saturday | 2026-12-05 19:31:09 | 110.4 | 110.52 | 110.4 | 110.52 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":110.4,"close":110.52,"high":110.52,"low":110.4,"value":717334389.43,"volume":0,"begin":"2026-12-05 00:00:00","end":"2026-12-05 19:31:09"} |
| 2026-12-06 | Sunday | 2026-12-06 19:31:29 | 110.52 | 110.6 | 110.52 | 110.53 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":110.52,"close":110.53,"high":110.6,"low":110.52,"value":657830887.29,"volume":0,"begin":"2026-12-06 00:00:00","end":"2026-12-06 19:31:29"} |

### CNYRUBF: 4 rows
| Event date | Weekday | Candle end | Open | High | Low | Close | Regime | Interpretation | Candidate research date | Payload identity | Full source payload |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2024-04-27 | Saturday | 2024-04-27 23:59:59 | 12.563 | 12.676 | 12.543 | 12.676 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":12.563,"close":12.676,"high":12.676,"low":12.543,"value":0,"volume":376737,"begin":"2024-04-27 00:00:00","end":"2024-04-27 23:59:59"} |
| 2024-11-02 | Saturday | 2024-11-02 23:59:59 | 13.65 | 13.699 | 13.615 | 13.659 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":13.65,"close":13.659,"high":13.699,"low":13.615,"value":0,"volume":758524,"begin":"2024-11-02 00:00:00","end":"2024-11-02 23:59:59"} |
| 2024-12-28 | Saturday | 2024-12-28 19:30:22 | 13.43 | 13.696 | 13.35 | 13.656 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":13.43,"close":13.656,"high":13.696,"low":13.35,"value":0,"volume":1788914,"begin":"2024-12-28 00:00:00","end":"2024-12-28 19:30:22"} |
| 2025-11-01 | Saturday | 2025-11-01 23:59:59 | 11.272 | 11.326 | 11.204 | 11.305 | OFFICIAL_WORKING_SATURDAY_REGULAR_SESSION | MOEX officially designated 2025-11-01 a working Saturday with normal trading on all markets; this is not an additional weekend session. | 2025-11-01 | no symbol/secid/session identity fields | {"open":11.272,"close":11.305,"high":11.326,"low":11.204,"value":0,"volume":1134589,"begin":"2025-11-01 00:00:00","end":"2025-11-01 23:59:59"} |

### IMOEXF: 6 rows
| Event date | Weekday | Candle end | Open | High | Low | Close | Regime | Interpretation | Candidate research date | Payload identity | Full source payload |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2024-04-27 | Saturday | 2024-04-27 23:59:59 | 3460.0 | 3470.5 | 3454.5 | 3467.0 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":3460,"close":3467,"high":3470.5,"low":3454.5,"value":0,"volume":6145,"begin":"2024-04-27 00:00:00","end":"2024-04-27 23:59:59"} |
| 2024-11-02 | Saturday | 2024-11-02 23:59:59 | 2584.0 | 2604.5 | 2576.5 | 2596.0 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":2584,"close":2596,"high":2604.5,"low":2576.5,"value":0,"volume":77605,"begin":"2024-11-02 00:00:00","end":"2024-11-02 23:59:59"} |
| 2024-12-28 | Saturday | 2024-12-28 19:30:22 | 2771.5 | 2799.5 | 2767.0 | 2796.5 | HISTORICAL_SPECIAL_DAY_OR_LABEL_ARTIFACT_REVIEW | Could be a historical special/shifted working day or a source date-label artifact; no calendar is applied. | UNRESOLVED | no symbol/secid/session identity fields | {"open":2771.5,"close":2796.5,"high":2799.5,"low":2767,"value":0,"volume":177121,"begin":"2024-12-28 00:00:00","end":"2024-12-28 19:30:22"} |
| 2025-08-16 | Saturday | 2025-08-16 23:59:59 | 2966.5 | 2970.0 | 2922.0 | 2949.5 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":2966.5,"close":2949.5,"high":2970,"low":2922,"value":0,"volume":221697,"begin":"2025-08-16 00:00:00","end":"2025-08-16 23:59:59"} |
| 2025-08-17 | Sunday | 2025-08-17 23:59:59 | 2947.0 | 2954.5 | 2932.0 | 2934.0 | WEEKEND_SESSION_SEMANTICS_UNVERIFIED | Weekend trading status and date-label rules for this specific instrument are unverified; do not infer them from other MOEX markets. | UNRESOLVED | no symbol/secid/session identity fields | {"open":2947,"close":2934,"high":2954.5,"low":2932,"value":0,"volume":74103,"begin":"2025-08-17 00:00:00","end":"2025-08-17 23:59:59"} |
| 2025-11-01 | Saturday | 2025-11-01 23:59:59 | 2524.0 | 2539.0 | 2502.5 | 2530.5 | OFFICIAL_WORKING_SATURDAY_REGULAR_SESSION | MOEX officially designated 2025-11-01 a working Saturday with normal trading on all markets; this is not an additional weekend session. | 2025-11-01 | no symbol/secid/session identity fields | {"open":2524,"close":2530.5,"high":2539,"low":2502.5,"value":0,"volume":528649,"begin":"2025-11-01 00:00:00","end":"2025-11-01 23:59:59"} |

## Partial MOEX proxy rows

These rows carry the stored is_partial=1 ingestion flag. The downloader sets it using candle_time date versus the download date; this diagnostic does not recompute it. The flag can become stale, and weekend-session rows may be assigned to the next trading date. Check candle_end and refresh status before interpreting the flag as current incompleteness.

| Instrument | Timestamp | Candle end | Open | High | Low | Close | Source payload |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CNYRUBF | 2026-12-07 00:00:00 | 2026-12-06 18:59:04 | 12.398 | 12.416 | 12.383 | 12.397 | {"open":12.398,"close":12.397,"high":12.416,"low":12.383,"value":0,"volume":126710,"begin":"2026-12-07 00:00:00","end":"2026-12-06 18:59:04"} |
| IMOEXF | 2026-12-07 00:00:00 | 2026-12-06 18:59:47 | 2277.5 | 2291.5 | 2267.5 | 2270.0 | {"open":2277.5,"close":2270,"high":2291.5,"low":2267.5,"value":0,"volume":136816,"begin":"2026-12-07 00:00:00","end":"2026-12-06 18:59:47"} |

## Candidate missing weekday ranges

### CNYRUB_TOM: 106 ranges
| From | To | Candidate weekdays |
| --- | --- | --- |
| 2013-04-18 | 2013-04-18 | 1 |
| 2013-04-22 | 2013-04-22 | 1 |
| 2013-04-26 | 2013-04-26 | 1 |
| 2013-05-01 | 2013-05-03 | 3 |
| 2013-05-09 | 2013-05-10 | 2 |
| 2013-05-20 | 2013-05-21 | 2 |
| 2013-05-23 | 2013-05-24 | 2 |
| 2013-05-30 | 2013-05-30 | 1 |
| 2013-06-12 | 2013-06-12 | 1 |
| 2013-07-03 | 2013-07-03 | 1 |
| 2013-08-08 | 2013-08-08 | 1 |
| 2013-11-04 | 2013-11-04 | 1 |
| 2013-12-31 | 2014-01-03 | 4 |
| 2014-01-06 | 2014-01-08 | 3 |
| 2014-03-10 | 2014-03-10 | 1 |
| 2014-05-01 | 2014-05-02 | 2 |
| 2014-05-09 | 2014-05-09 | 1 |
| 2014-06-12 | 2014-06-12 | 1 |
| 2014-11-04 | 2014-11-04 | 1 |
| 2014-12-31 | 2015-01-02 | 3 |
| 2015-01-07 | 2015-01-07 | 1 |
| 2015-02-23 | 2015-02-23 | 1 |
| 2015-03-09 | 2015-03-09 | 1 |
| 2015-05-01 | 2015-05-01 | 1 |
| 2015-05-04 | 2015-05-04 | 1 |
| 2015-05-11 | 2015-05-11 | 1 |
| 2015-06-12 | 2015-06-12 | 1 |
| 2015-11-04 | 2015-11-04 | 1 |
| 2015-12-31 | 2016-01-01 | 2 |
| 2016-01-07 | 2016-01-08 | 2 |
| 2016-02-23 | 2016-02-23 | 1 |
| 2016-03-08 | 2016-03-08 | 1 |
| 2016-05-02 | 2016-05-03 | 2 |
| 2016-05-09 | 2016-05-09 | 1 |
| 2016-06-13 | 2016-06-13 | 1 |
| 2016-11-04 | 2016-11-04 | 1 |
| 2017-01-02 | 2017-01-02 | 1 |
| 2017-02-23 | 2017-02-23 | 1 |
| 2017-03-08 | 2017-03-08 | 1 |
| 2017-05-01 | 2017-05-01 | 1 |
| 2017-05-08 | 2017-05-09 | 2 |
| 2017-06-12 | 2017-06-12 | 1 |
| 2017-11-06 | 2017-11-06 | 1 |
| 2018-01-01 | 2018-01-02 | 2 |
| 2018-01-08 | 2018-01-08 | 1 |
| 2018-02-23 | 2018-02-23 | 1 |
| 2018-03-08 | 2018-03-08 | 1 |
| 2018-05-01 | 2018-05-01 | 1 |
| 2018-05-09 | 2018-05-09 | 1 |
| 2018-06-12 | 2018-06-12 | 1 |
| 2018-11-05 | 2018-11-05 | 1 |
| 2018-12-31 | 2019-01-02 | 3 |
| 2019-01-07 | 2019-01-07 | 1 |
| 2019-03-08 | 2019-03-08 | 1 |
| 2019-05-01 | 2019-05-01 | 1 |
| 2019-05-03 | 2019-05-03 | 1 |
| 2019-05-09 | 2019-05-09 | 1 |
| 2019-06-12 | 2019-06-12 | 1 |
| 2019-11-04 | 2019-11-04 | 1 |
| 2019-12-31 | 2020-01-02 | 3 |
| 2020-01-07 | 2020-01-07 | 1 |
| 2020-02-24 | 2020-02-24 | 1 |
| 2020-03-09 | 2020-03-09 | 1 |
| 2020-05-01 | 2020-05-01 | 1 |
| 2020-05-11 | 2020-05-11 | 1 |
| 2020-06-12 | 2020-06-12 | 1 |
| 2020-06-24 | 2020-06-24 | 1 |
| 2020-07-01 | 2020-07-01 | 1 |
| 2020-11-04 | 2020-11-04 | 1 |
| 2020-12-31 | 2021-01-01 | 2 |
| 2021-01-07 | 2021-01-07 | 1 |
| 2021-02-23 | 2021-02-23 | 1 |
| 2021-03-08 | 2021-03-08 | 1 |
| 2021-05-03 | 2021-05-03 | 1 |
| 2021-11-04 | 2021-11-04 | 1 |
| 2021-12-31 | 2021-12-31 | 1 |
| 2022-03-07 | 2022-03-08 | 2 |
| 2022-05-02 | 2022-05-03 | 2 |
| 2022-05-09 | 2022-05-10 | 2 |
| 2022-06-13 | 2022-06-13 | 1 |
| 2022-11-04 | 2022-11-04 | 1 |
| 2023-01-02 | 2023-01-02 | 1 |
| 2023-02-23 | 2023-02-23 | 1 |
| 2023-03-08 | 2023-03-08 | 1 |
| 2023-05-01 | 2023-05-01 | 1 |
| 2023-05-09 | 2023-05-09 | 1 |
| 2023-06-12 | 2023-06-12 | 1 |
| 2024-01-01 | 2024-01-02 | 2 |
| 2024-02-23 | 2024-02-23 | 1 |
| 2024-03-08 | 2024-03-08 | 1 |
| 2024-05-01 | 2024-05-01 | 1 |
| 2024-05-09 | 2024-05-09 | 1 |
| 2024-06-12 | 2024-06-12 | 1 |
| 2024-11-04 | 2024-11-04 | 1 |
| 2024-12-31 | 2025-01-02 | 3 |
| 2025-01-07 | 2025-01-07 | 1 |
| 2025-05-01 | 2025-05-01 | 1 |
| 2025-05-09 | 2025-05-09 | 1 |
| 2025-06-12 | 2025-06-12 | 1 |
| 2025-11-04 | 2025-11-04 | 1 |
| 2025-12-31 | 2026-01-02 | 3 |
| 2026-01-07 | 2026-01-07 | 1 |
| 2026-02-23 | 2026-02-23 | 1 |
| 2026-05-01 | 2026-05-01 | 1 |
| 2026-06-12 | 2026-06-12 | 1 |
| 2026-11-04 | 2026-11-04 | 1 |

### IMOEX: 235 ranges
| From | To | Candidate weekdays |
| --- | --- | --- |
| 1997-11-07 | 1997-11-07 | 1 |
| 1997-12-12 | 1997-12-12 | 1 |
| 1997-12-31 | 1998-01-02 | 3 |
| 1998-01-05 | 1998-01-05 | 1 |
| 1998-01-07 | 1998-01-07 | 1 |
| 1998-03-09 | 1998-03-09 | 1 |
| 1998-05-01 | 1998-05-01 | 1 |
| 1998-05-04 | 1998-05-04 | 1 |
| 1998-05-11 | 1998-05-11 | 1 |
| 1998-06-12 | 1998-06-12 | 1 |
| 1998-11-09 | 1998-11-09 | 1 |
| 1998-12-14 | 1998-12-14 | 1 |
| 1999-01-01 | 1999-01-01 | 1 |
| 1999-01-04 | 1999-01-04 | 1 |
| 1999-01-07 | 1999-01-08 | 2 |
| 1999-03-08 | 1999-03-08 | 1 |
| 1999-05-03 | 1999-05-04 | 2 |
| 1999-05-10 | 1999-05-10 | 1 |
| 1999-06-14 | 1999-06-14 | 1 |
| 1999-11-08 | 1999-11-08 | 1 |
| 1999-12-13 | 1999-12-13 | 1 |
| 1999-12-31 | 1999-12-31 | 1 |
| 2000-01-03 | 2000-01-04 | 2 |
| 2000-01-07 | 2000-01-07 | 1 |
| 2000-03-08 | 2000-03-08 | 1 |
| 2000-05-01 | 2000-05-02 | 2 |
| 2000-05-08 | 2000-05-09 | 2 |
| 2000-06-12 | 2000-06-12 | 1 |
| 2000-11-06 | 2000-11-07 | 2 |
| 2000-12-11 | 2000-12-12 | 2 |
| 2000-12-29 | 2000-12-29 | 1 |
| 2001-01-01 | 2001-01-02 | 2 |
| 2001-01-08 | 2001-01-08 | 1 |
| 2001-03-08 | 2001-03-09 | 2 |
| 2001-04-30 | 2001-05-02 | 3 |
| 2001-05-09 | 2001-05-09 | 1 |
| 2001-06-11 | 2001-06-12 | 2 |
| 2001-11-07 | 2001-11-07 | 1 |
| 2001-12-12 | 2001-12-12 | 1 |
| 2001-12-31 | 2002-01-02 | 3 |
| 2002-01-07 | 2002-01-07 | 1 |
| 2002-02-25 | 2002-02-25 | 1 |
| 2002-03-08 | 2002-03-08 | 1 |
| 2002-05-01 | 2002-05-03 | 3 |
| 2002-05-09 | 2002-05-10 | 2 |
| 2002-05-28 | 2002-05-28 | 1 |
| 2002-06-12 | 2002-06-12 | 1 |
| 2002-11-07 | 2002-11-08 | 2 |
| 2002-12-12 | 2002-12-13 | 2 |
| 2003-01-01 | 2003-01-03 | 3 |
| 2003-01-06 | 2003-01-07 | 2 |
| 2003-02-24 | 2003-02-24 | 1 |
| 2003-03-10 | 2003-03-10 | 1 |
| 2003-05-01 | 2003-05-02 | 2 |
| 2003-05-09 | 2003-05-09 | 1 |
| 2003-06-12 | 2003-06-13 | 2 |
| 2003-11-07 | 2003-11-07 | 1 |
| 2003-12-12 | 2003-12-12 | 1 |
| 2003-12-31 | 2004-01-02 | 3 |
| 2004-01-07 | 2004-01-07 | 1 |
| 2004-02-23 | 2004-02-23 | 1 |
| 2004-03-08 | 2004-03-08 | 1 |
| 2004-05-03 | 2004-05-04 | 2 |
| 2004-05-10 | 2004-05-10 | 1 |
| 2004-06-14 | 2004-06-14 | 1 |
| 2004-11-08 | 2004-11-08 | 1 |
| 2004-12-13 | 2004-12-13 | 1 |
| 2004-12-31 | 2004-12-31 | 1 |
| 2005-01-03 | 2005-01-07 | 5 |
| 2005-01-10 | 2005-01-10 | 1 |
| 2005-02-23 | 2005-02-23 | 1 |
| 2005-03-07 | 2005-03-08 | 2 |
| 2005-05-02 | 2005-05-02 | 1 |
| 2005-05-09 | 2005-05-10 | 2 |
| 2005-06-13 | 2005-06-13 | 1 |
| 2005-11-04 | 2005-11-04 | 1 |
| 2006-01-02 | 2006-01-06 | 5 |
| 2006-01-09 | 2006-01-09 | 1 |
| 2006-02-23 | 2006-02-24 | 2 |
| 2006-03-08 | 2006-03-08 | 1 |
| 2006-05-01 | 2006-05-01 | 1 |
| 2006-05-08 | 2006-05-09 | 2 |
| 2006-06-12 | 2006-06-12 | 1 |
| 2006-11-06 | 2006-11-06 | 1 |
| 2007-01-01 | 2007-01-05 | 5 |
| 2007-01-08 | 2007-01-08 | 1 |
| 2007-02-23 | 2007-02-23 | 1 |
| 2007-03-08 | 2007-03-08 | 1 |
| 2007-04-30 | 2007-05-01 | 2 |
| 2007-05-09 | 2007-05-09 | 1 |
| 2007-06-11 | 2007-06-12 | 2 |
| 2007-11-05 | 2007-11-05 | 1 |
| 2007-12-31 | 2008-01-04 | 5 |
| 2008-01-07 | 2008-01-08 | 2 |
| 2008-02-25 | 2008-02-25 | 1 |
| 2008-03-10 | 2008-03-10 | 1 |
| 2008-05-01 | 2008-05-02 | 2 |
| 2008-05-09 | 2008-05-09 | 1 |
| 2008-06-12 | 2008-06-13 | 2 |
| 2008-11-03 | 2008-11-04 | 2 |
| 2009-01-01 | 2009-01-02 | 2 |
| 2009-01-05 | 2009-01-09 | 5 |
| 2009-02-23 | 2009-02-23 | 1 |
| 2009-03-09 | 2009-03-09 | 1 |
| 2009-05-01 | 2009-05-01 | 1 |
| 2009-05-11 | 2009-05-11 | 1 |
| 2009-06-12 | 2009-06-12 | 1 |
| 2009-11-04 | 2009-11-04 | 1 |
| 2010-01-01 | 2010-01-01 | 1 |
| 2010-01-04 | 2010-01-08 | 5 |
| 2010-02-22 | 2010-02-23 | 2 |
| 2010-03-08 | 2010-03-08 | 1 |
| 2010-05-03 | 2010-05-03 | 1 |
| 2010-05-10 | 2010-05-10 | 1 |
| 2010-06-14 | 2010-06-14 | 1 |
| 2010-11-04 | 2010-11-05 | 2 |
| 2010-12-31 | 2010-12-31 | 1 |
| 2011-01-03 | 2011-01-07 | 5 |
| 2011-01-10 | 2011-01-10 | 1 |
| 2011-02-23 | 2011-02-23 | 1 |
| 2011-03-07 | 2011-03-08 | 2 |
| 2011-05-02 | 2011-05-02 | 1 |
| 2011-05-09 | 2011-05-09 | 1 |
| 2011-06-13 | 2011-06-13 | 1 |
| 2011-11-04 | 2011-11-04 | 1 |
| 2012-01-02 | 2012-01-02 | 1 |
| 2012-02-23 | 2012-02-23 | 1 |
| 2012-03-08 | 2012-03-09 | 2 |
| 2012-04-30 | 2012-05-01 | 2 |
| 2012-05-09 | 2012-05-09 | 1 |
| 2012-06-11 | 2012-06-12 | 2 |
| 2012-11-05 | 2012-11-05 | 1 |
| 2012-12-31 | 2013-01-04 | 5 |
| 2013-01-07 | 2013-01-07 | 1 |
| 2013-03-08 | 2013-03-08 | 1 |
| 2013-05-01 | 2013-05-01 | 1 |
| 2013-05-09 | 2013-05-09 | 1 |
| 2013-06-12 | 2013-06-12 | 1 |
| 2013-11-04 | 2013-11-04 | 1 |
| 2013-12-31 | 2014-01-03 | 4 |
| 2014-01-07 | 2014-01-07 | 1 |
| 2014-03-10 | 2014-03-10 | 1 |
| 2014-05-01 | 2014-05-01 | 1 |
| 2014-05-09 | 2014-05-09 | 1 |
| 2014-06-12 | 2014-06-13 | 2 |
| 2014-11-04 | 2014-11-04 | 1 |
| 2014-12-31 | 2015-01-02 | 3 |
| 2015-01-07 | 2015-01-07 | 1 |
| 2015-02-23 | 2015-02-23 | 1 |
| 2015-03-09 | 2015-03-09 | 1 |
| 2015-05-01 | 2015-05-01 | 1 |
| 2015-05-04 | 2015-05-04 | 1 |
| 2015-05-11 | 2015-05-11 | 1 |
| 2015-06-12 | 2015-06-12 | 1 |
| 2015-11-04 | 2015-11-04 | 1 |
| 2015-12-31 | 2016-01-01 | 2 |
| 2016-01-07 | 2016-01-08 | 2 |
| 2016-02-23 | 2016-02-23 | 1 |
| 2016-03-08 | 2016-03-08 | 1 |
| 2016-05-02 | 2016-05-03 | 2 |
| 2016-05-09 | 2016-05-09 | 1 |
| 2016-06-13 | 2016-06-13 | 1 |
| 2016-11-04 | 2016-11-04 | 1 |
| 2017-01-02 | 2017-01-02 | 1 |
| 2017-02-23 | 2017-02-23 | 1 |
| 2017-03-08 | 2017-03-08 | 1 |
| 2017-05-01 | 2017-05-01 | 1 |
| 2017-05-08 | 2017-05-09 | 2 |
| 2017-06-12 | 2017-06-12 | 1 |
| 2017-11-06 | 2017-11-06 | 1 |
| 2018-01-01 | 2018-01-02 | 2 |
| 2018-01-08 | 2018-01-08 | 1 |
| 2018-02-23 | 2018-02-23 | 1 |
| 2018-03-08 | 2018-03-08 | 1 |
| 2018-05-01 | 2018-05-01 | 1 |
| 2018-05-09 | 2018-05-09 | 1 |
| 2018-06-12 | 2018-06-12 | 1 |
| 2018-11-05 | 2018-11-05 | 1 |
| 2018-12-31 | 2019-01-02 | 3 |
| 2019-01-07 | 2019-01-07 | 1 |
| 2019-03-08 | 2019-03-08 | 1 |
| 2019-05-01 | 2019-05-01 | 1 |
| 2019-05-09 | 2019-05-09 | 1 |
| 2019-06-12 | 2019-06-12 | 1 |
| 2019-11-04 | 2019-11-04 | 1 |
| 2019-12-31 | 2020-01-02 | 3 |
| 2020-01-07 | 2020-01-07 | 1 |
| 2020-02-24 | 2020-02-24 | 1 |
| 2020-03-09 | 2020-03-09 | 1 |
| 2020-05-01 | 2020-05-01 | 1 |
| 2020-05-11 | 2020-05-11 | 1 |
| 2020-06-12 | 2020-06-12 | 1 |
| 2020-06-24 | 2020-06-24 | 1 |
| 2020-07-01 | 2020-07-01 | 1 |
| 2020-11-04 | 2020-11-04 | 1 |
| 2020-12-31 | 2021-01-01 | 2 |
| 2021-01-07 | 2021-01-07 | 1 |
| 2021-02-23 | 2021-02-23 | 1 |
| 2021-03-08 | 2021-03-08 | 1 |
| 2021-05-03 | 2021-05-03 | 1 |
| 2021-11-04 | 2021-11-04 | 1 |
| 2021-12-31 | 2021-12-31 | 1 |
| 2022-02-23 | 2022-02-23 | 1 |
| 2022-02-28 | 2022-03-04 | 5 |
| 2022-03-07 | 2022-03-11 | 5 |
| 2022-03-14 | 2022-03-18 | 5 |
| 2022-03-21 | 2022-03-23 | 3 |
| 2022-05-02 | 2022-05-03 | 2 |
| 2022-05-09 | 2022-05-10 | 2 |
| 2022-06-13 | 2022-06-13 | 1 |
| 2022-11-04 | 2022-11-04 | 1 |
| 2023-01-02 | 2023-01-02 | 1 |
| 2023-02-23 | 2023-02-23 | 1 |
| 2023-03-08 | 2023-03-08 | 1 |
| 2023-05-01 | 2023-05-01 | 1 |
| 2023-05-09 | 2023-05-09 | 1 |
| 2023-06-12 | 2023-06-12 | 1 |
| 2024-01-01 | 2024-01-02 | 2 |
| 2024-02-23 | 2024-02-23 | 1 |
| 2024-03-08 | 2024-03-08 | 1 |
| 2024-05-01 | 2024-05-01 | 1 |
| 2024-05-09 | 2024-05-09 | 1 |
| 2024-06-12 | 2024-06-12 | 1 |
| 2024-11-04 | 2024-11-04 | 1 |
| 2024-12-31 | 2025-01-02 | 3 |
| 2025-01-07 | 2025-01-07 | 1 |
| 2025-05-01 | 2025-05-01 | 1 |
| 2025-05-09 | 2025-05-09 | 1 |
| 2025-06-12 | 2025-06-12 | 1 |
| 2025-11-04 | 2025-11-04 | 1 |
| 2025-12-31 | 2026-01-02 | 3 |
| 2026-01-07 | 2026-01-07 | 1 |
| 2026-02-23 | 2026-02-23 | 1 |
| 2026-05-01 | 2026-05-01 | 1 |
| 2026-06-12 | 2026-06-12 | 1 |

### RGBI: 190 ranges
| From | To | Candidate weekdays |
| --- | --- | --- |
| 2002-12-31 | 2003-01-03 | 4 |
| 2003-01-06 | 2003-01-07 | 2 |
| 2003-02-24 | 2003-02-24 | 1 |
| 2003-03-10 | 2003-03-10 | 1 |
| 2003-05-01 | 2003-05-02 | 2 |
| 2003-05-09 | 2003-05-09 | 1 |
| 2003-06-12 | 2003-06-13 | 2 |
| 2003-11-07 | 2003-11-07 | 1 |
| 2003-12-12 | 2003-12-12 | 1 |
| 2003-12-31 | 2004-01-02 | 3 |
| 2004-01-07 | 2004-01-07 | 1 |
| 2004-02-23 | 2004-02-23 | 1 |
| 2004-03-08 | 2004-03-08 | 1 |
| 2004-05-03 | 2004-05-04 | 2 |
| 2004-05-10 | 2004-05-10 | 1 |
| 2004-06-14 | 2004-06-14 | 1 |
| 2004-11-08 | 2004-11-08 | 1 |
| 2004-12-13 | 2004-12-13 | 1 |
| 2004-12-31 | 2004-12-31 | 1 |
| 2005-01-03 | 2005-01-07 | 5 |
| 2005-01-10 | 2005-01-10 | 1 |
| 2005-02-23 | 2005-02-23 | 1 |
| 2005-03-07 | 2005-03-08 | 2 |
| 2005-05-02 | 2005-05-02 | 1 |
| 2005-05-09 | 2005-05-10 | 2 |
| 2005-06-13 | 2005-06-13 | 1 |
| 2005-06-17 | 2005-06-17 | 1 |
| 2005-11-04 | 2005-11-04 | 1 |
| 2005-12-30 | 2005-12-30 | 1 |
| 2006-01-02 | 2006-01-06 | 5 |
| 2006-01-09 | 2006-01-09 | 1 |
| 2006-02-23 | 2006-02-24 | 2 |
| 2006-03-08 | 2006-03-08 | 1 |
| 2006-05-01 | 2006-05-01 | 1 |
| 2006-05-08 | 2006-05-09 | 2 |
| 2006-06-12 | 2006-06-12 | 1 |
| 2006-11-06 | 2006-11-06 | 1 |
| 2006-12-29 | 2006-12-29 | 1 |
| 2007-01-01 | 2007-01-05 | 5 |
| 2007-01-08 | 2007-01-08 | 1 |
| 2007-02-23 | 2007-02-23 | 1 |
| 2007-03-08 | 2007-03-08 | 1 |
| 2007-04-30 | 2007-05-01 | 2 |
| 2007-05-09 | 2007-05-09 | 1 |
| 2007-06-11 | 2007-06-12 | 2 |
| 2007-11-02 | 2007-11-02 | 1 |
| 2007-11-05 | 2007-11-05 | 1 |
| 2007-11-07 | 2007-11-08 | 2 |
| 2007-12-31 | 2008-01-04 | 5 |
| 2008-01-07 | 2008-01-08 | 2 |
| 2008-02-25 | 2008-02-25 | 1 |
| 2008-03-10 | 2008-03-10 | 1 |
| 2008-05-01 | 2008-05-02 | 2 |
| 2008-05-09 | 2008-05-09 | 1 |
| 2008-06-12 | 2008-06-13 | 2 |
| 2008-11-03 | 2008-11-04 | 2 |
| 2008-12-31 | 2009-01-02 | 3 |
| 2009-01-05 | 2009-01-09 | 5 |
| 2009-02-23 | 2009-02-23 | 1 |
| 2009-03-09 | 2009-03-09 | 1 |
| 2009-05-01 | 2009-05-01 | 1 |
| 2009-05-11 | 2009-05-11 | 1 |
| 2009-06-12 | 2009-06-12 | 1 |
| 2009-11-04 | 2009-11-04 | 1 |
| 2009-12-31 | 2010-01-01 | 2 |
| 2010-01-04 | 2010-01-08 | 5 |
| 2010-02-22 | 2010-02-23 | 2 |
| 2010-03-08 | 2010-03-08 | 1 |
| 2010-05-03 | 2010-05-03 | 1 |
| 2010-05-10 | 2010-05-10 | 1 |
| 2010-06-14 | 2010-06-14 | 1 |
| 2010-11-04 | 2010-11-05 | 2 |
| 2010-12-31 | 2010-12-31 | 1 |
| 2011-01-03 | 2011-01-07 | 5 |
| 2011-01-10 | 2011-01-10 | 1 |
| 2011-02-23 | 2011-02-23 | 1 |
| 2011-03-07 | 2011-03-08 | 2 |
| 2011-05-02 | 2011-05-02 | 1 |
| 2011-05-09 | 2011-05-09 | 1 |
| 2011-06-13 | 2011-06-13 | 1 |
| 2011-11-04 | 2011-11-04 | 1 |
| 2012-01-02 | 2012-01-02 | 1 |
| 2012-02-23 | 2012-02-23 | 1 |
| 2012-03-08 | 2012-03-09 | 2 |
| 2012-04-30 | 2012-05-01 | 2 |
| 2012-05-09 | 2012-05-09 | 1 |
| 2012-06-11 | 2012-06-12 | 2 |
| 2012-11-05 | 2012-11-05 | 1 |
| 2012-12-31 | 2013-01-04 | 5 |
| 2013-01-07 | 2013-01-07 | 1 |
| 2013-03-08 | 2013-03-08 | 1 |
| 2013-05-01 | 2013-05-01 | 1 |
| 2013-05-09 | 2013-05-09 | 1 |
| 2013-06-12 | 2013-06-12 | 1 |
| 2013-11-04 | 2013-11-04 | 1 |
| 2013-12-31 | 2014-01-03 | 4 |
| 2014-01-07 | 2014-01-07 | 1 |
| 2014-03-10 | 2014-03-10 | 1 |
| 2014-05-01 | 2014-05-01 | 1 |
| 2014-05-09 | 2014-05-09 | 1 |
| 2014-06-12 | 2014-06-13 | 2 |
| 2014-11-04 | 2014-11-04 | 1 |
| 2014-12-31 | 2015-01-02 | 3 |
| 2015-01-07 | 2015-01-07 | 1 |
| 2015-02-23 | 2015-02-23 | 1 |
| 2015-03-09 | 2015-03-09 | 1 |
| 2015-05-01 | 2015-05-01 | 1 |
| 2015-05-04 | 2015-05-04 | 1 |
| 2015-05-11 | 2015-05-11 | 1 |
| 2015-06-12 | 2015-06-12 | 1 |
| 2015-11-04 | 2015-11-04 | 1 |
| 2015-12-31 | 2016-01-01 | 2 |
| 2016-01-07 | 2016-01-08 | 2 |
| 2016-02-23 | 2016-02-23 | 1 |
| 2016-03-08 | 2016-03-08 | 1 |
| 2016-05-02 | 2016-05-03 | 2 |
| 2016-05-09 | 2016-05-09 | 1 |
| 2016-06-13 | 2016-06-13 | 1 |
| 2016-11-04 | 2016-11-04 | 1 |
| 2017-01-02 | 2017-01-02 | 1 |
| 2017-02-23 | 2017-02-23 | 1 |
| 2017-03-08 | 2017-03-08 | 1 |
| 2017-05-01 | 2017-05-01 | 1 |
| 2017-05-08 | 2017-05-09 | 2 |
| 2017-06-12 | 2017-06-12 | 1 |
| 2017-11-06 | 2017-11-06 | 1 |
| 2018-01-01 | 2018-01-02 | 2 |
| 2018-01-08 | 2018-01-08 | 1 |
| 2018-02-23 | 2018-02-23 | 1 |
| 2018-03-08 | 2018-03-08 | 1 |
| 2018-05-01 | 2018-05-01 | 1 |
| 2018-05-09 | 2018-05-09 | 1 |
| 2018-06-12 | 2018-06-12 | 1 |
| 2018-11-05 | 2018-11-05 | 1 |
| 2018-12-31 | 2019-01-02 | 3 |
| 2019-01-07 | 2019-01-07 | 1 |
| 2019-03-08 | 2019-03-08 | 1 |
| 2019-05-01 | 2019-05-01 | 1 |
| 2019-05-09 | 2019-05-09 | 1 |
| 2019-06-12 | 2019-06-12 | 1 |
| 2019-11-04 | 2019-11-04 | 1 |
| 2019-12-31 | 2020-01-02 | 3 |
| 2020-01-07 | 2020-01-07 | 1 |
| 2020-02-24 | 2020-02-24 | 1 |
| 2020-03-09 | 2020-03-09 | 1 |
| 2020-05-01 | 2020-05-01 | 1 |
| 2020-05-11 | 2020-05-11 | 1 |
| 2020-06-12 | 2020-06-12 | 1 |
| 2020-06-24 | 2020-06-24 | 1 |
| 2020-07-01 | 2020-07-01 | 1 |
| 2020-11-04 | 2020-11-04 | 1 |
| 2020-12-31 | 2021-01-01 | 2 |
| 2021-01-07 | 2021-01-07 | 1 |
| 2021-02-23 | 2021-02-23 | 1 |
| 2021-03-08 | 2021-03-08 | 1 |
| 2021-05-03 | 2021-05-03 | 1 |
| 2021-11-04 | 2021-11-04 | 1 |
| 2021-12-31 | 2021-12-31 | 1 |
| 2022-01-07 | 2022-01-07 | 1 |
| 2022-02-23 | 2022-02-23 | 1 |
| 2022-02-28 | 2022-03-04 | 5 |
| 2022-03-07 | 2022-03-11 | 5 |
| 2022-03-14 | 2022-03-18 | 5 |
| 2022-05-02 | 2022-05-03 | 2 |
| 2022-05-09 | 2022-05-10 | 2 |
| 2022-06-13 | 2022-06-13 | 1 |
| 2022-11-04 | 2022-11-04 | 1 |
| 2023-01-02 | 2023-01-02 | 1 |
| 2023-02-23 | 2023-02-23 | 1 |
| 2023-03-08 | 2023-03-08 | 1 |
| 2023-05-01 | 2023-05-01 | 1 |
| 2023-05-09 | 2023-05-09 | 1 |
| 2023-06-12 | 2023-06-12 | 1 |
| 2024-01-01 | 2024-01-02 | 2 |
| 2024-02-23 | 2024-02-23 | 1 |
| 2024-03-08 | 2024-03-08 | 1 |
| 2024-05-01 | 2024-05-01 | 1 |
| 2024-05-09 | 2024-05-09 | 1 |
| 2024-06-12 | 2024-06-12 | 1 |
| 2024-11-04 | 2024-11-04 | 1 |
| 2024-12-31 | 2025-01-02 | 3 |
| 2025-01-07 | 2025-01-07 | 1 |
| 2025-05-01 | 2025-05-01 | 1 |
| 2025-05-09 | 2025-05-09 | 1 |
| 2025-06-12 | 2025-06-12 | 1 |
| 2025-11-04 | 2025-11-04 | 1 |
| 2025-12-31 | 2026-01-02 | 3 |
| 2026-01-07 | 2026-01-07 | 1 |
| 2026-02-23 | 2026-02-23 | 1 |
| 2026-05-01 | 2026-05-01 | 1 |

### CNYRUBF: 29 ranges
| From | To | Candidate weekdays |
| --- | --- | --- |
| 2022-05-02 | 2022-05-03 | 2 |
| 2022-05-09 | 2022-05-10 | 2 |
| 2022-06-13 | 2022-06-13 | 1 |
| 2022-11-04 | 2022-11-04 | 1 |
| 2023-01-02 | 2023-01-02 | 1 |
| 2023-02-23 | 2023-02-23 | 1 |
| 2023-03-08 | 2023-03-08 | 1 |
| 2023-05-01 | 2023-05-01 | 1 |
| 2023-05-09 | 2023-05-09 | 1 |
| 2023-06-12 | 2023-06-12 | 1 |
| 2024-01-01 | 2024-01-02 | 2 |
| 2024-02-23 | 2024-02-23 | 1 |
| 2024-03-08 | 2024-03-08 | 1 |
| 2024-05-01 | 2024-05-01 | 1 |
| 2024-05-09 | 2024-05-09 | 1 |
| 2024-06-12 | 2024-06-12 | 1 |
| 2024-11-04 | 2024-11-04 | 1 |
| 2024-12-31 | 2025-01-02 | 3 |
| 2025-01-07 | 2025-01-07 | 1 |
| 2025-05-01 | 2025-05-01 | 1 |
| 2025-05-09 | 2025-05-09 | 1 |
| 2025-06-12 | 2025-06-12 | 1 |
| 2025-11-04 | 2025-11-04 | 1 |
| 2025-12-31 | 2026-01-02 | 3 |
| 2026-01-07 | 2026-01-07 | 1 |
| 2026-02-23 | 2026-02-23 | 1 |
| 2026-05-01 | 2026-05-01 | 1 |
| 2026-06-12 | 2026-06-12 | 1 |
| 2026-11-04 | 2026-11-04 | 1 |

### IMOEXF: 19 ranges
| From | To | Candidate weekdays |
| --- | --- | --- |
| 2024-01-01 | 2024-01-02 | 2 |
| 2024-02-23 | 2024-02-23 | 1 |
| 2024-03-08 | 2024-03-08 | 1 |
| 2024-05-01 | 2024-05-01 | 1 |
| 2024-05-09 | 2024-05-09 | 1 |
| 2024-06-12 | 2024-06-12 | 1 |
| 2024-11-04 | 2024-11-04 | 1 |
| 2024-12-31 | 2025-01-02 | 3 |
| 2025-01-07 | 2025-01-07 | 1 |
| 2025-05-01 | 2025-05-01 | 1 |
| 2025-05-09 | 2025-05-09 | 1 |
| 2025-06-12 | 2025-06-12 | 1 |
| 2025-11-04 | 2025-11-04 | 1 |
| 2025-12-31 | 2026-01-02 | 3 |
| 2026-01-07 | 2026-01-07 | 1 |
| 2026-02-23 | 2026-02-23 | 1 |
| 2026-05-01 | 2026-05-01 | 1 |
| 2026-06-12 | 2026-06-12 | 1 |
| 2026-11-04 | 2026-11-04 | 1 |

## Interpretation boundaries

- Weekend labels before the modern weekend-trading regimes are not automatically errors; they may reflect historical special/shifted working days or date-label conventions.
- From 2025-06-28 through 2026-09-25, weekend IMOEX-labelled rows are quarantined from the official IMOEX close series because additional-session index calculation used IMOEX2.
- 2025-11-01 was an official working Saturday: MOEX announced normal trading on all markets, and the IMOEX close 2532.66 matches the Bank of Russia daily index table. It is a regular official IMOEX observation, not an IMOEX2 additional-session value.
- From 2026-09-26, weekend index values are event observations. The candidate research date shown is the next observed weekday IMOEX row, not a calendar-certified first working day. Preserve both dates and confirm against the official session calendar before processing.
- For CNYRUB_TOM, RGBI, CNYRUBF and IMOEXF, the IMOEX index regime must not be blindly applied. Their weekend rows remain individually classified as requiring instrument-specific session confirmation.
- The script does not infer special weekday sessions, certify holidays, or turn absent weekdays into confirmed missing sessions.
- No row is deleted, corrected, forward-filled, resampled, relabelled in SQLite or synthesized.

## Audit decision

This report is evidence for manual session classification. It is not a clean calendar or a final processing mask. Unresolved rows must remain quarantined or explicitly accepted before the data-quality audit can close.

