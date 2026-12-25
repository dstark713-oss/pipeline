# Selector Stage II — Oracle report

- **Status:** COMPLETED
- **Runtime:** 0.00 sec (0.00 min)
- **Panel rows (U10 + U7):** 458,456
- **Date-score observations:** 323,616
- **Decision panel SHA-256:** aadf24c551767bbd5a2d26e6645a5bfda90c6fe64cf7dcd88e6df1e2e768202c
- **H3-B forecasts SHA-256:** c7d32d10f7786faf0f9b962e6b255079c0acc2bbb2abc0d15b5398ea83506b02
- **Horizons:** H5, H20
- **Bootstrap:** 2,000 repetitions; seed 29

## 1. Coverage

Denominators are explicit: target coverage = valid price targets / all panel rows. T4 eligibility = valid price targets with a matched H3-B expanding OOS EWMA forecast / valid price targets. H3-B forecasts outside valid target rows are reported separately and do not count as T4 coverage.

| Universe | H | All panel rows | Valid price targets | Target coverage, % | T4-eligible targets | T4 / valid targets, % | Valid targets missing H3-B | All H3-B forecasts | Vendor-assumption rows |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U10 | 5 | 134840 | 77187 | 57.24340 | 15763 | 20.42183 | 61424 | 15763 | 19295 |
| U10 | 20 | 134840 | 72878 | 54.04776 | 15397 | 21.12709 | 57481 | 15397 | 16511 |
| U7 | 5 | 94388 | 57892 | 61.33407 | 11377 | 19.65211 | 46515 | 11377 | 0 |
| U7 | 20 | 94388 | 56367 | 59.71840 | 11101 | 19.69415 | 45266 | 11101 | 0 |

### Instrument-level coverage

| Universe | Instrument | H | Rows | Valid targets | Target coverage, % | H3-B forecasts | T4 eligible | T4 / valid targets, % | Valid targets missing H3-B | H3-B outside valid targets | Mean interval, days | Median interval, days |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U10 | BRENT_FUT_YAHOO | 5 | 13484 | 6330 | 46.94453 | 1462 | 1462 | 23.09637 | 4868 | 0 | 7.70611 | 7.00000 |
| U10 | BRENT_FUT_YAHOO | 20 | 13484 | 5398 | 40.03263 | 1432 | 1432 | 26.52834 | 3966 | 0 | 30.24304 | 29.00000 |
| U10 | BTCUSDT_SPOT | 5 | 13484 | 4454 | 33.03174 | 2188 | 2188 | 49.12438 | 2266 | 0 | 5.00000 | 5.00000 |
| U10 | BTCUSDT_SPOT | 20 | 13484 | 4439 | 32.92050 | 2173 | 2173 | 48.95247 | 2266 | 0 | 20.00000 | 20.00000 |
| U10 | CNYRUB_TOM | 5 | 13484 | 4972 | 36.87333 | 1409 | 1409 | 28.33870 | 3563 | 0 | 7.42257 | 7.00000 |
| U10 | CNYRUB_TOM | 20 | 13484 | 4950 | 36.71018 | 1337 | 1337 | 27.01010 | 3613 | 0 | 29.27273 | 28.00000 |
| U10 | COPPER_FUT_YAHOO | 5 | 13484 | 7576 | 56.18511 | 1462 | 1462 | 19.29778 | 6114 | 0 | 7.95961 | 7.00000 |
| U10 | COPPER_FUT_YAHOO | 20 | 13484 | 5873 | 43.55532 | 1432 | 1432 | 24.38277 | 4441 | 0 | 31.10135 | 30.00000 |
| U10 | ETHUSDT_SPOT | 5 | 13484 | 3305 | 24.51053 | 2188 | 2188 | 66.20272 | 1117 | 0 | 5.00000 | 5.00000 |
| U10 | ETHUSDT_SPOT | 20 | 13484 | 3290 | 24.39929 | 2173 | 2173 | 66.04863 | 1117 | 0 | 20.00000 | 20.00000 |
| U10 | GOLD_FUT_YAHOO | 5 | 13484 | 5389 | 39.96589 | 1462 | 1462 | 27.12934 | 3927 | 0 | 7.40449 | 7.00000 |
| U10 | GOLD_FUT_YAHOO | 20 | 13484 | 5240 | 38.86087 | 1432 | 1432 | 27.32824 | 3808 | 0 | 29.37320 | 29.00000 |
| U10 | IMOEX | 5 | 13484 | 10180 | 75.49689 | 1346 | 1346 | 13.22200 | 8834 | 0 | 7.63851 | 7.00000 |
| U10 | IMOEX | 20 | 13484 | 9456 | 70.12756 | 1274 | 1274 | 13.47293 | 8182 | 0 | 29.74593 | 28.00000 |
| U10 | NASDAQ100_INDEX | 5 | 13484 | 13475 | 99.93325 | 1503 | 1503 | 11.15399 | 11972 | 0 | 7.38746 | 7.00000 |
| U10 | NASDAQ100_INDEX | 20 | 13484 | 13454 | 99.77751 | 1488 | 1488 | 11.05991 | 11966 | 0 | 29.32095 | 29.00000 |
| U10 | RGBI | 5 | 13484 | 8031 | 59.55948 | 1240 | 1240 | 15.44017 | 6791 | 0 | 7.70794 | 7.00000 |
| U10 | RGBI | 20 | 13484 | 7324 | 54.31623 | 1168 | 1168 | 15.94757 | 6156 | 0 | 29.93949 | 28.00000 |
| U10 | SP500_INDEX | 5 | 13484 | 13475 | 99.93325 | 1503 | 1503 | 11.15399 | 11972 | 0 | 7.38746 | 7.00000 |
| U10 | SP500_INDEX | 20 | 13484 | 13454 | 99.77751 | 1488 | 1488 | 11.05991 | 11966 | 0 | 29.32095 | 29.00000 |
| U7 | BTCUSDT_SPOT | 5 | 13484 | 4454 | 33.03174 | 2188 | 2188 | 49.12438 | 2266 | 0 | 5.00000 | 5.00000 |
| U7 | BTCUSDT_SPOT | 20 | 13484 | 4439 | 32.92050 | 2173 | 2173 | 48.95247 | 2266 | 0 | 20.00000 | 20.00000 |
| U7 | CNYRUB_TOM | 5 | 13484 | 4972 | 36.87333 | 1409 | 1409 | 28.33870 | 3563 | 0 | 7.42257 | 7.00000 |
| U7 | CNYRUB_TOM | 20 | 13484 | 4950 | 36.71018 | 1337 | 1337 | 27.01010 | 3613 | 0 | 29.27273 | 28.00000 |
| U7 | ETHUSDT_SPOT | 5 | 13484 | 3305 | 24.51053 | 2188 | 2188 | 66.20272 | 1117 | 0 | 5.00000 | 5.00000 |
| U7 | ETHUSDT_SPOT | 20 | 13484 | 3290 | 24.39929 | 2173 | 2173 | 66.04863 | 1117 | 0 | 20.00000 | 20.00000 |
| U7 | IMOEX | 5 | 13484 | 10180 | 75.49689 | 1346 | 1346 | 13.22200 | 8834 | 0 | 7.63851 | 7.00000 |
| U7 | IMOEX | 20 | 13484 | 9456 | 70.12756 | 1274 | 1274 | 13.47293 | 8182 | 0 | 29.74593 | 28.00000 |
| U7 | NASDAQ100_INDEX | 5 | 13484 | 13475 | 99.93325 | 1503 | 1503 | 11.15399 | 11972 | 0 | 7.38746 | 7.00000 |
| U7 | NASDAQ100_INDEX | 20 | 13484 | 13454 | 99.77751 | 1488 | 1488 | 11.05991 | 11966 | 0 | 29.32095 | 29.00000 |
| U7 | RGBI | 5 | 13484 | 8031 | 59.55948 | 1240 | 1240 | 15.44017 | 6791 | 0 | 7.70794 | 7.00000 |
| U7 | RGBI | 20 | 13484 | 7324 | 54.31623 | 1168 | 1168 | 15.94757 | 6156 | 0 | 29.93949 | 28.00000 |
| U7 | SP500_INDEX | 5 | 13484 | 13475 | 99.93325 | 1503 | 1503 | 11.15399 | 11972 | 0 | 7.38746 | 7.00000 |
| U7 | SP500_INDEX | 20 | 13484 | 13454 | 99.77751 | 1488 | 1488 | 11.05991 | 11966 | 0 | 29.32095 | 29.00000 |

This separates missing target data from missing risk forecasts. A low T4 count is not automatically a bad target: it can be an H3-B warm-up/OOS-coverage limitation. Conversely, if H3-B availability clusters by instrument or period, T4's eligible cross-section is compositionally selected.

### Calendar-year coverage

| Universe | H | Year | Rows | Valid targets | H3-B forecasts | T4 eligible | Target coverage, % | T4 / valid targets, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U10 | 5 | 1990 | 3640 | 726 | 0 | 0 | 19.94505 | 0.00000 |
| U10 | 5 | 1991 | 3650 | 730 | 0 | 0 | 20.00000 | 0.00000 |
| U10 | 5 | 1992 | 3660 | 732 | 0 | 0 | 20.00000 | 0.00000 |
| U10 | 5 | 1993 | 3650 | 730 | 0 | 0 | 20.00000 | 0.00000 |
| U10 | 5 | 1994 | 3650 | 730 | 0 | 0 | 20.00000 | 0.00000 |
| U10 | 5 | 1995 | 3650 | 730 | 0 | 0 | 20.00000 | 0.00000 |
| U10 | 5 | 1996 | 3660 | 732 | 0 | 0 | 20.00000 | 0.00000 |
| U10 | 5 | 1997 | 3650 | 830 | 0 | 0 | 22.73973 | 0.00000 |
| U10 | 5 | 1998 | 3650 | 1093 | 0 | 0 | 29.94521 | 0.00000 |
| U10 | 5 | 1999 | 3650 | 1084 | 0 | 0 | 29.69863 | 0.00000 |
| U10 | 5 | 2000 | 3660 | 1160 | 0 | 0 | 31.69399 | 0.00000 |
| U10 | 5 | 2001 | 3650 | 1337 | 0 | 0 | 36.63014 | 0.00000 |
| U10 | 5 | 2002 | 3650 | 1336 | 0 | 0 | 36.60274 | 0.00000 |
| U10 | 5 | 2003 | 3650 | 1448 | 0 | 0 | 39.67123 | 0.00000 |
| U10 | 5 | 2004 | 3660 | 1537 | 0 | 0 | 41.99454 | 0.00000 |
| U10 | 5 | 2005 | 3650 | 1541 | 0 | 0 | 42.21918 | 0.00000 |
| U10 | 5 | 2006 | 3650 | 1523 | 0 | 0 | 41.72603 | 0.00000 |
| U10 | 5 | 2007 | 3650 | 1729 | 0 | 0 | 47.36986 | 0.00000 |
| U10 | 5 | 2008 | 3660 | 1677 | 0 | 0 | 45.81967 | 0.00000 |
| U10 | 5 | 2009 | 3650 | 1768 | 0 | 0 | 48.43836 | 0.00000 |
| U10 | 5 | 2010 | 3650 | 1895 | 0 | 0 | 51.91781 | 0.00000 |
| U10 | 5 | 2011 | 3650 | 1894 | 0 | 0 | 51.89041 | 0.00000 |
| U10 | 5 | 2012 | 3660 | 2438 | 0 | 0 | 66.61202 | 0.00000 |
| U10 | 5 | 2013 | 3650 | 2718 | 0 | 0 | 74.46575 | 0.00000 |
| U10 | 5 | 2014 | 3650 | 3007 | 0 | 0 | 82.38356 | 0.00000 |
| U10 | 5 | 2015 | 3650 | 3275 | 0 | 0 | 89.72603 | 0.00000 |
| U10 | 5 | 2016 | 3660 | 3246 | 0 | 0 | 88.68852 | 0.00000 |
| U10 | 5 | 2017 | 3650 | 3337 | 0 | 0 | 91.42466 | 0.00000 |
| U10 | 5 | 2018 | 3650 | 3634 | 0 | 0 | 99.56164 | 0.00000 |
| U10 | 5 | 2019 | 3650 | 3640 | 0 | 0 | 99.72603 | 0.00000 |
| U10 | 5 | 2020 | 3660 | 3660 | 241 | 241 | 100.00000 | 6.58470 |
| U10 | 5 | 2021 | 3650 | 3650 | 2671 | 2671 | 100.00000 | 73.17808 |
| U10 | 5 | 2022 | 3650 | 3650 | 2714 | 2714 | 100.00000 | 74.35616 |
| U10 | 5 | 2023 | 3650 | 3650 | 2745 | 2745 | 100.00000 | 75.20548 |
| U10 | 5 | 2024 | 3660 | 3660 | 2566 | 2566 | 100.00000 | 70.10929 |
| U10 | 5 | 2025 | 3650 | 3602 | 2553 | 2553 | 98.68493 | 70.87729 |
| U10 | 5 | 2026 | 3360 | 3058 | 2273 | 2273 | 91.01190 | 74.32963 |
| U10 | 20 | 1990 | 3640 | 726 | 0 | 0 | 19.94505 | 0.00000 |
| U10 | 20 | 1991 | 3650 | 730 | 0 | 0 | 20.00000 | 0.00000 |
| U10 | 20 | 1992 | 3660 | 732 | 0 | 0 | 20.00000 | 0.00000 |
| U10 | 20 | 1993 | 3650 | 730 | 0 | 0 | 20.00000 | 0.00000 |
| U10 | 20 | 1994 | 3650 | 730 | 0 | 0 | 20.00000 | 0.00000 |
| U10 | 20 | 1995 | 3650 | 730 | 0 | 0 | 20.00000 | 0.00000 |
| U10 | 20 | 1996 | 3660 | 732 | 0 | 0 | 20.00000 | 0.00000 |
| U10 | 20 | 1997 | 3650 | 830 | 0 | 0 | 22.73973 | 0.00000 |
| U10 | 20 | 1998 | 3650 | 1071 | 0 | 0 | 29.34247 | 0.00000 |
| U10 | 20 | 1999 | 3650 | 1084 | 0 | 0 | 29.69863 | 0.00000 |
| U10 | 20 | 2000 | 3660 | 1055 | 0 | 0 | 28.82514 | 0.00000 |
| U10 | 20 | 2001 | 3650 | 1096 | 0 | 0 | 30.02740 | 0.00000 |
| U10 | 20 | 2002 | 3650 | 1097 | 0 | 0 | 30.05479 | 0.00000 |
| U10 | 20 | 2003 | 3650 | 1243 | 0 | 0 | 34.05479 | 0.00000 |
| U10 | 20 | 2004 | 3660 | 1464 | 0 | 0 | 40.00000 | 0.00000 |
| U10 | 20 | 2005 | 3650 | 1328 | 0 | 0 | 36.38356 | 0.00000 |
| U10 | 20 | 2006 | 3650 | 1333 | 0 | 0 | 36.52055 | 0.00000 |
| U10 | 20 | 2007 | 3650 | 1475 | 0 | 0 | 40.41096 | 0.00000 |
| U10 | 20 | 2008 | 3660 | 1205 | 0 | 0 | 32.92350 | 0.00000 |
| U10 | 20 | 2009 | 3650 | 1311 | 0 | 0 | 35.91781 | 0.00000 |
| U10 | 20 | 2010 | 3650 | 1449 | 0 | 0 | 39.69863 | 0.00000 |
| U10 | 20 | 2011 | 3650 | 1571 | 0 | 0 | 43.04110 | 0.00000 |
| U10 | 20 | 2012 | 3660 | 2225 | 0 | 0 | 60.79235 | 0.00000 |
| U10 | 20 | 2013 | 3650 | 2486 | 0 | 0 | 68.10959 | 0.00000 |
| U10 | 20 | 2014 | 3650 | 2975 | 0 | 0 | 81.50685 | 0.00000 |
| U10 | 20 | 2015 | 3650 | 3211 | 0 | 0 | 87.97260 | 0.00000 |
| U10 | 20 | 2016 | 3660 | 3153 | 0 | 0 | 86.14754 | 0.00000 |
| U10 | 20 | 2017 | 3650 | 3331 | 0 | 0 | 91.26027 | 0.00000 |
| U10 | 20 | 2018 | 3650 | 3590 | 0 | 0 | 98.35616 | 0.00000 |
| U10 | 20 | 2019 | 3650 | 3618 | 0 | 0 | 99.12329 | 0.00000 |
| U10 | 20 | 2020 | 3660 | 3660 | 241 | 241 | 100.00000 | 6.58470 |
| U10 | 20 | 2021 | 3650 | 3650 | 2626 | 2626 | 100.00000 | 71.94521 |
| U10 | 20 | 2022 | 3650 | 3650 | 2714 | 2714 | 100.00000 | 74.35616 |
| U10 | 20 | 2023 | 3650 | 3650 | 2745 | 2745 | 100.00000 | 75.20548 |
| U10 | 20 | 2024 | 3660 | 3660 | 2440 | 2440 | 100.00000 | 66.66667 |
| U10 | 20 | 2025 | 3650 | 3491 | 2508 | 2508 | 95.64384 | 71.84188 |
| U10 | 20 | 2026 | 3360 | 2806 | 2123 | 2123 | 83.51190 | 75.65930 |
| U7 | 5 | 1990 | 2548 | 726 | 0 | 0 | 28.49294 | 0.00000 |
| U7 | 5 | 1991 | 2555 | 730 | 0 | 0 | 28.57143 | 0.00000 |
| U7 | 5 | 1992 | 2562 | 732 | 0 | 0 | 28.57143 | 0.00000 |
| U7 | 5 | 1993 | 2555 | 730 | 0 | 0 | 28.57143 | 0.00000 |
| U7 | 5 | 1994 | 2555 | 730 | 0 | 0 | 28.57143 | 0.00000 |
| U7 | 5 | 1995 | 2555 | 730 | 0 | 0 | 28.57143 | 0.00000 |
| U7 | 5 | 1996 | 2562 | 732 | 0 | 0 | 28.57143 | 0.00000 |
| U7 | 5 | 1997 | 2555 | 830 | 0 | 0 | 32.48532 | 0.00000 |
| U7 | 5 | 1998 | 2555 | 1093 | 0 | 0 | 42.77886 | 0.00000 |
| U7 | 5 | 1999 | 2555 | 1084 | 0 | 0 | 42.42661 | 0.00000 |
| U7 | 5 | 2000 | 2562 | 1067 | 0 | 0 | 41.64715 | 0.00000 |
| U7 | 5 | 2001 | 2555 | 1058 | 0 | 0 | 41.40900 | 0.00000 |
| U7 | 5 | 2002 | 2555 | 1050 | 0 | 0 | 41.09589 | 0.00000 |
| U7 | 5 | 2003 | 2555 | 1325 | 0 | 0 | 51.85910 | 0.00000 |
| U7 | 5 | 2004 | 2562 | 1464 | 0 | 0 | 57.14286 | 0.00000 |
| U7 | 5 | 2005 | 2555 | 1420 | 0 | 0 | 55.57730 | 0.00000 |
| U7 | 5 | 2006 | 2555 | 1414 | 0 | 0 | 55.34247 | 0.00000 |
| U7 | 5 | 2007 | 2555 | 1424 | 0 | 0 | 55.73386 | 0.00000 |
| U7 | 5 | 2008 | 2562 | 1229 | 0 | 0 | 47.97034 | 0.00000 |
| U7 | 5 | 2009 | 2555 | 1357 | 0 | 0 | 53.11155 | 0.00000 |
| U7 | 5 | 2010 | 2555 | 1337 | 0 | 0 | 52.32877 | 0.00000 |
| U7 | 5 | 2011 | 2555 | 1442 | 0 | 0 | 56.43836 | 0.00000 |
| U7 | 5 | 2012 | 2562 | 1382 | 0 | 0 | 53.94223 | 0.00000 |
| U7 | 5 | 2013 | 2555 | 1720 | 0 | 0 | 67.31898 | 0.00000 |
| U7 | 5 | 2014 | 2555 | 1930 | 0 | 0 | 75.53816 | 0.00000 |
| U7 | 5 | 2015 | 2555 | 2190 | 0 | 0 | 85.71429 | 0.00000 |
| U7 | 5 | 2016 | 2562 | 2196 | 0 | 0 | 85.71429 | 0.00000 |
| U7 | 5 | 2017 | 2555 | 2242 | 0 | 0 | 87.74951 | 0.00000 |
| U7 | 5 | 2018 | 2555 | 2555 | 0 | 0 | 100.00000 | 0.00000 |
| U7 | 5 | 2019 | 2555 | 2555 | 0 | 0 | 100.00000 | 0.00000 |
| U7 | 5 | 2020 | 2562 | 2562 | 175 | 175 | 100.00000 | 6.83060 |
| U7 | 5 | 2021 | 2555 | 2555 | 1915 | 1915 | 100.00000 | 74.95108 |
| U7 | 5 | 2022 | 2555 | 2555 | 1958 | 1958 | 100.00000 | 76.63405 |
| U7 | 5 | 2023 | 2555 | 2555 | 1992 | 1992 | 100.00000 | 77.96477 |
| U7 | 5 | 2024 | 2562 | 2562 | 1813 | 1813 | 100.00000 | 70.76503 |
| U7 | 5 | 2025 | 2555 | 2555 | 1929 | 1929 | 100.00000 | 75.49902 |
| U7 | 5 | 2026 | 2352 | 2074 | 1595 | 1595 | 88.18027 | 76.90453 |
| U7 | 20 | 1990 | 2548 | 726 | 0 | 0 | 28.49294 | 0.00000 |
| U7 | 20 | 1991 | 2555 | 730 | 0 | 0 | 28.57143 | 0.00000 |
| U7 | 20 | 1992 | 2562 | 732 | 0 | 0 | 28.57143 | 0.00000 |
| U7 | 20 | 1993 | 2555 | 730 | 0 | 0 | 28.57143 | 0.00000 |
| U7 | 20 | 1994 | 2555 | 730 | 0 | 0 | 28.57143 | 0.00000 |
| U7 | 20 | 1995 | 2555 | 730 | 0 | 0 | 28.57143 | 0.00000 |
| U7 | 20 | 1996 | 2562 | 732 | 0 | 0 | 28.57143 | 0.00000 |
| U7 | 20 | 1997 | 2555 | 830 | 0 | 0 | 32.48532 | 0.00000 |
| U7 | 20 | 1998 | 2555 | 1071 | 0 | 0 | 41.91781 | 0.00000 |
| U7 | 20 | 1999 | 2555 | 1084 | 0 | 0 | 42.42661 | 0.00000 |
| U7 | 20 | 2000 | 2562 | 1004 | 0 | 0 | 39.18813 | 0.00000 |
| U7 | 20 | 2001 | 2555 | 971 | 0 | 0 | 38.00391 | 0.00000 |
| U7 | 20 | 2002 | 2555 | 964 | 0 | 0 | 37.72994 | 0.00000 |
| U7 | 20 | 2003 | 2555 | 1212 | 0 | 0 | 47.43640 | 0.00000 |
| U7 | 20 | 2004 | 2562 | 1464 | 0 | 0 | 57.14286 | 0.00000 |
| U7 | 20 | 2005 | 2555 | 1328 | 0 | 0 | 51.97652 | 0.00000 |
| U7 | 20 | 2006 | 2555 | 1330 | 0 | 0 | 52.05479 | 0.00000 |
| U7 | 20 | 2007 | 2555 | 1334 | 0 | 0 | 52.21135 | 0.00000 |
| U7 | 20 | 2008 | 2562 | 1005 | 0 | 0 | 39.22717 | 0.00000 |
| U7 | 20 | 2009 | 2555 | 1205 | 0 | 0 | 47.16243 | 0.00000 |
| U7 | 20 | 2010 | 2555 | 1190 | 0 | 0 | 46.57534 | 0.00000 |
| U7 | 20 | 2011 | 2555 | 1394 | 0 | 0 | 54.55969 | 0.00000 |
| U7 | 20 | 2012 | 2562 | 1254 | 0 | 0 | 48.94614 | 0.00000 |
| U7 | 20 | 2013 | 2555 | 1720 | 0 | 0 | 67.31898 | 0.00000 |
| U7 | 20 | 2014 | 2555 | 1930 | 0 | 0 | 75.53816 | 0.00000 |
| U7 | 20 | 2015 | 2555 | 2190 | 0 | 0 | 85.71429 | 0.00000 |
| U7 | 20 | 2016 | 2562 | 2196 | 0 | 0 | 85.71429 | 0.00000 |
| U7 | 20 | 2017 | 2555 | 2242 | 0 | 0 | 87.74951 | 0.00000 |
| U7 | 20 | 2018 | 2555 | 2555 | 0 | 0 | 100.00000 | 0.00000 |
| U7 | 20 | 2019 | 2555 | 2555 | 0 | 0 | 100.00000 | 0.00000 |
| U7 | 20 | 2020 | 2562 | 2562 | 175 | 175 | 100.00000 | 6.83060 |
| U7 | 20 | 2021 | 2555 | 2555 | 1870 | 1870 | 100.00000 | 73.18982 |
| U7 | 20 | 2022 | 2555 | 2555 | 1958 | 1958 | 100.00000 | 76.63405 |
| U7 | 20 | 2023 | 2555 | 2555 | 1992 | 1992 | 100.00000 | 77.96477 |
| U7 | 20 | 2024 | 2562 | 2562 | 1687 | 1687 | 100.00000 | 65.84699 |
| U7 | 20 | 2025 | 2555 | 2555 | 1929 | 1929 | 100.00000 | 75.49902 |
| U7 | 20 | 2026 | 2352 | 1885 | 1490 | 1490 | 80.14456 | 79.04509 |

### Target exclusions by source status

| Universe | H | Target status | Rows |
| --- | --- | --- | --- |
| U10 | 5 | CONTINUITY_BREAK | 3959 |
| U10 | 5 | NO_FUTURE_HORIZON | 71 |
| U10 | 5 | NO_PRIOR_ANCHOR | 53623 |
| U10 | 5 | OK | 57892 |
| U10 | 5 | VENDOR_CONTINUOUS_ASSUMPTION | 19295 |
| U10 | 20 | CONTINUITY_BREAK | 8069 |
| U10 | 20 | NO_FUTURE_HORIZON | 270 |
| U10 | 20 | NO_PRIOR_ANCHOR | 53623 |
| U10 | 20 | OK | 56367 |
| U10 | 20 | VENDOR_CONTINUOUS_ASSUMPTION | 16511 |
| U7 | 5 | CONTINUITY_BREAK | 1176 |
| U7 | 5 | NO_FUTURE_HORIZON | 47 |
| U7 | 5 | NO_PRIOR_ANCHOR | 35273 |
| U7 | 5 | OK | 57892 |
| U7 | 20 | CONTINUITY_BREAK | 2565 |
| U7 | 20 | NO_FUTURE_HORIZON | 183 |
| U7 | 20 | NO_PRIOR_ANCHOR | 35273 |
| U7 | 20 | OK | 56367 |

## 2. T1–T3 target diagnostics

T1 is the realized sign label; T2 is the realized cross-sectional tercile; T3 is the realized log-return regression target. All three are hindsight target diagnostics, not model forecasts.

| Universe | H | N | Mean log return | Median log return | Std log return | P01 | P05 | P25 | P75 | P95 | P99 | Min | Max | Mean simple return | Median simple return | Positive, % | r <= -1 rows |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U10 | 5 | 77187 | 0.00170 | 0.00179 | 0.04386 | -0.13470 | -0.06039 | -0.01342 | 0.01802 | 0.06026 | 0.13124 | -0.75006 | 0.66700 | 0.00266 | 0.00179 | 54.23711 | 0 |
| U10 | 20 | 72878 | 0.00708 | 0.00734 | 0.09037 | -0.27681 | -0.11992 | -0.02439 | 0.04100 | 0.12794 | 0.29178 | -0.86551 | 0.84240 | 0.01123 | 0.00737 | 57.35064 | 0 |
| U7 | 5 | 57892 | 0.00203 | 0.00183 | 0.04529 | -0.14611 | -0.06068 | -0.01197 | 0.01720 | 0.06175 | 0.14342 | -0.75006 | 0.66700 | 0.00305 | 0.00183 | 54.89187 | 0 |
| U7 | 20 | 56367 | 0.00826 | 0.00791 | 0.09382 | -0.29919 | -0.12274 | -0.02134 | 0.04027 | 0.13658 | 0.31706 | -0.86040 | 0.84240 | 0.01275 | 0.00794 | 58.58038 | 0 |

| Universe | H | Dates | T1 positive fraction | T1 exact-zero observations | T2 top-minus-bottom tercile spread | All instruments negative, % |
| --- | --- | --- | --- | --- | --- | --- |
| U10 | 5 | 13478 | 0.54707 | 118 | 0.06019 | 13.39219 |
| U10 | 20 | 13463 | 0.58209 | 51 | 0.12178 | 13.78593 |
| U7 | 5 | 13478 | 0.55136 | 79 | 0.06144 | 15.62546 |
| U7 | 20 | 13463 | 0.59049 | 28 | 0.12577 | 15.11550 |

T3 return values are decimal units (0.01 = 1%). T3 is descriptive here. Using realized future T3 itself as a score would trivially reproduce the hindsight ranking and is not evidence of regression forecast quality. T3 predictive quality must later be evaluated from genuinely OOS predictions with regression losses and calibration diagnostics.

## 3. Hindsight ranking and risk-adjusted score diagnostics

| Universe | H | Score | Valid dates | Mean instruments/date | Selected top-1 minus matched cross-section | Bootstrap CI low | Bootstrap CI high | Mean selected top-1 | Matched hindsight top-1 | Matched hindsight headroom | Headroom CI low | Headroom CI high | Selection regret vs hindsight | Regret CI low | Regret CI high | Mean top-3 | Matched cross-section mean | Selected top-1 negative, % | All candidates negative, % | Block length, dates |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U10 | 5 | oracle_hindsight_score | 13478 | 5.72689 | 0.03695 | 0.03538 | 0.03849 | 0.03875 | 0.03875 | 0.03695 | 0.03549 | 0.03862 | 0.00000 | 0.00000 | 0.00000 | 0.01829 | 0.00181 | 13.39219 | 13.39219 | 9 |
| U10 | 5 | t4a_return_per_vol | 2188 | 7.20430 | 0.03885 | 0.03612 | 0.04156 | 0.04066 | 0.05010 | 0.04829 | 0.04553 | 0.05136 | 0.00944 | 0.00818 | 0.01074 | 0.02532 | 0.00182 | 13.29982 | 13.29982 | 9 |
| U10 | 5 | t4c_lambda_0.25 | 2188 | 7.20430 | 0.04780 | 0.04501 | 0.05082 | 0.04961 | 0.05010 | 0.04829 | 0.04548 | 0.05120 | 0.00049 | 0.00040 | 0.00058 | 0.02738 | 0.00182 | 13.80256 | 13.29982 | 9 |
| U10 | 5 | t4c_lambda_0.5 | 2188 | 7.20430 | 0.04608 | 0.04321 | 0.04909 | 0.04789 | 0.05010 | 0.04829 | 0.04561 | 0.05136 | 0.00221 | 0.00189 | 0.00255 | 0.02633 | 0.00182 | 14.39671 | 13.29982 | 9 |
| U10 | 5 | t4c_lambda_1 | 2188 | 7.20430 | 0.04036 | 0.03764 | 0.04326 | 0.04217 | 0.05010 | 0.04829 | 0.04547 | 0.05108 | 0.00793 | 0.00707 | 0.00883 | 0.02314 | 0.00182 | 16.68190 | 13.29982 | 9 |
| U10 | 5 | t4c_lambda_2 | 2188 | 7.20430 | 0.02623 | 0.02347 | 0.02909 | 0.02805 | 0.05010 | 0.04829 | 0.04548 | 0.05124 | 0.02206 | 0.02015 | 0.02403 | 0.01559 | 0.00182 | 25.95978 | 13.29982 | 9 |
| U10 | 20 | oracle_hindsight_score | 13463 | 5.41321 | 0.07396 | 0.06782 | 0.08056 | 0.08098 | 0.08098 | 0.07396 | 0.06786 | 0.08064 | 0.00000 | 0.00000 | 0.00000 | 0.03811 | 0.00702 | 13.78593 | 13.78593 | 32 |
| U10 | 20 | t4a_return_per_vol | 2173 | 7.08560 | 0.08573 | 0.07644 | 0.09660 | 0.09282 | 0.10866 | 0.10157 | 0.09123 | 0.11278 | 0.01584 | 0.01180 | 0.02019 | 0.05581 | 0.00709 | 13.02347 | 13.02347 | 32 |
| U10 | 20 | t4c_lambda_0.25 | 2173 | 7.08560 | 0.10062 | 0.09028 | 0.11191 | 0.10771 | 0.10866 | 0.10157 | 0.09116 | 0.11325 | 0.00095 | 0.00074 | 0.00118 | 0.05989 | 0.00709 | 13.25357 | 13.02347 | 32 |
| U10 | 20 | t4c_lambda_0.5 | 2173 | 7.08560 | 0.09836 | 0.08812 | 0.10998 | 0.10544 | 0.10866 | 0.10157 | 0.09093 | 0.11252 | 0.00322 | 0.00258 | 0.00385 | 0.05815 | 0.00709 | 13.62172 | 13.02347 | 32 |
| U10 | 20 | t4c_lambda_1 | 2173 | 7.08560 | 0.09002 | 0.08000 | 0.10114 | 0.09710 | 0.10866 | 0.10157 | 0.09123 | 0.11318 | 0.01156 | 0.00932 | 0.01404 | 0.05214 | 0.00709 | 15.18638 | 13.02347 | 32 |
| U10 | 20 | t4c_lambda_2 | 2173 | 7.08560 | 0.06274 | 0.05323 | 0.07340 | 0.06982 | 0.10866 | 0.10157 | 0.09067 | 0.11320 | 0.03883 | 0.03197 | 0.04684 | 0.03765 | 0.00709 | 22.64151 | 13.02347 | 32 |
| U7 | 5 | oracle_hindsight_score | 13478 | 4.29530 | 0.03120 | 0.02985 | 0.03273 | 0.03314 | 0.03314 | 0.03120 | 0.02986 | 0.03255 | 0.00000 | 0.00000 | 0.00000 | 0.01307 | 0.00194 | 15.62546 | 15.62546 | 8 |
| U7 | 5 | t4a_return_per_vol | 2188 | 5.19973 | 0.03348 | 0.03086 | 0.03616 | 0.03526 | 0.04263 | 0.04086 | 0.03802 | 0.04373 | 0.00738 | 0.00634 | 0.00853 | 0.01889 | 0.00177 | 15.21938 | 15.21938 | 8 |
| U7 | 5 | t4c_lambda_0.25 | 2188 | 5.19973 | 0.04031 | 0.03761 | 0.04324 | 0.04208 | 0.04263 | 0.04086 | 0.03817 | 0.04375 | 0.00055 | 0.00044 | 0.00067 | 0.02036 | 0.00177 | 15.85923 | 15.21938 | 8 |
| U7 | 5 | t4c_lambda_0.5 | 2188 | 5.19973 | 0.03863 | 0.03590 | 0.04142 | 0.04040 | 0.04263 | 0.04086 | 0.03818 | 0.04363 | 0.00223 | 0.00191 | 0.00260 | 0.01941 | 0.00177 | 16.77331 | 15.21938 | 8 |
| U7 | 5 | t4c_lambda_1 | 2188 | 5.19973 | 0.03325 | 0.03052 | 0.03629 | 0.03502 | 0.04263 | 0.04086 | 0.03817 | 0.04383 | 0.00761 | 0.00673 | 0.00851 | 0.01679 | 0.00177 | 20.65814 | 15.21938 | 8 |
| U7 | 5 | t4c_lambda_2 | 2188 | 5.19973 | 0.02019 | 0.01760 | 0.02294 | 0.02197 | 0.04263 | 0.04086 | 0.03814 | 0.04382 | 0.02067 | 0.01867 | 0.02269 | 0.01161 | 0.00177 | 31.26143 | 15.21938 | 8 |
| U7 | 20 | oracle_hindsight_score | 13463 | 4.18681 | 0.06469 | 0.05889 | 0.07061 | 0.07249 | 0.07249 | 0.06469 | 0.05911 | 0.07081 | 0.00000 | 0.00000 | 0.00000 | 0.03031 | 0.00781 | 15.11550 | 15.11550 | 32 |
| U7 | 20 | t4a_return_per_vol | 2173 | 5.10861 | 0.07535 | 0.06532 | 0.08603 | 0.08224 | 0.09422 | 0.08734 | 0.07682 | 0.09921 | 0.01198 | 0.00906 | 0.01506 | 0.04206 | 0.00688 | 15.73861 | 15.73861 | 32 |
| U7 | 20 | t4c_lambda_0.25 | 2173 | 5.10861 | 0.08624 | 0.07575 | 0.09795 | 0.09312 | 0.09422 | 0.08734 | 0.07741 | 0.09920 | 0.00110 | 0.00081 | 0.00142 | 0.04507 | 0.00688 | 15.96871 | 15.73861 | 32 |
| U7 | 20 | t4c_lambda_0.5 | 2173 | 5.10861 | 0.08388 | 0.07334 | 0.09536 | 0.09076 | 0.09422 | 0.08734 | 0.07752 | 0.09905 | 0.00346 | 0.00264 | 0.00431 | 0.04358 | 0.00688 | 16.79705 | 15.73861 | 32 |
| U7 | 20 | t4c_lambda_1 | 2173 | 5.10861 | 0.07632 | 0.06574 | 0.08761 | 0.08320 | 0.09422 | 0.08734 | 0.07673 | 0.09898 | 0.01102 | 0.00866 | 0.01362 | 0.03895 | 0.00688 | 18.49977 | 15.73861 | 32 |
| U7 | 20 | t4c_lambda_2 | 2173 | 5.10861 | 0.05176 | 0.04180 | 0.06229 | 0.05865 | 0.09422 | 0.08734 | 0.07654 | 0.09854 | 0.03558 | 0.02892 | 0.04331 | 0.02789 | 0.00688 | 26.92131 | 15.73861 | 32 |

Each score is evaluated only on dates and instruments where that score is available. The matched hindsight top-1 is recalculated on exactly that same cross-section. Therefore selected top-1 cannot exceed its matched hindsight top-1; the difference is reported as selection regret. Valid dates and mean instruments/date expose the smaller H3-B-covered sample. These are hindsight diagnostics, not forecast skill or tradable strategy results.

## 4. Rank agreement

| Score A | Score B | Dates | Mean Spearman | Median Spearman | Mean Kendall |
| --- | --- | --- | --- | --- | --- |
| t4a_return_per_vol | t4c_lambda_0.25 | 1553 | 0.83184 | 0.89286 | 0.72569 |
| t4a_return_per_vol | t4c_lambda_0.5 | 1553 | 0.79941 | 0.86667 | 0.69277 |
| t4a_return_per_vol | t4c_lambda_1 | 1553 | 0.69416 | 0.78571 | 0.58619 |
| t4a_return_per_vol | t4c_lambda_2 | 1553 | 0.45844 | 0.53571 | 0.36834 |
| t4c_lambda_0.25 | t4c_lambda_0.5 | 1553 | 0.94741 | 0.96429 | 0.89370 |
| t4c_lambda_0.25 | t4c_lambda_1 | 1553 | 0.80845 | 0.89091 | 0.71344 |
| t4c_lambda_0.25 | t4c_lambda_2 | 1553 | 0.56144 | 0.67857 | 0.46950 |
| t4c_lambda_0.5 | t4c_lambda_1 | 1553 | 0.89593 | 0.95076 | 0.81974 |
| t4c_lambda_0.5 | t4c_lambda_2 | 1553 | 0.67338 | 0.78571 | 0.57580 |
| t4c_lambda_1 | t4c_lambda_2 | 1553 | 0.84332 | 0.91515 | 0.75606 |

T4b Gaussian ES is a fixed positive multiple of the same EWMA sigma used by T4a. Its ranking is mathematically identical, so it is excluded from separate score comparisons and inference.

## 5. Non-overlapping origin sensitivity

| Universe | H | Score | Calendar stride, days | Valid origins | Selected top-1 minus matched cross-section | Matched hindsight headroom | Selection regret |
| --- | --- | --- | --- | --- | --- | --- | --- |
| U10 | 5 | oracle_hindsight_score | 9 | 1498 | 0.03744 | 0.03744 | 0.00000 |
| U10 | 5 | t4a_return_per_vol | 9 | 244 | 0.03646 | 0.04574 | 0.00928 |
| U10 | 5 | t4c_lambda_0.25 | 9 | 244 | 0.04519 | 0.04574 | 0.00055 |
| U10 | 5 | t4c_lambda_0.5 | 9 | 244 | 0.04359 | 0.04574 | 0.00215 |
| U10 | 5 | t4c_lambda_1 | 9 | 244 | 0.03748 | 0.04574 | 0.00826 |
| U10 | 5 | t4c_lambda_2 | 9 | 244 | 0.02201 | 0.04574 | 0.02373 |
| U10 | 20 | oracle_hindsight_score | 32 | 421 | 0.07373 | 0.07373 | 0.00000 |
| U10 | 20 | t4a_return_per_vol | 32 | 68 | 0.08120 | 0.10192 | 0.02072 |
| U10 | 20 | t4c_lambda_0.25 | 32 | 68 | 0.10113 | 0.10192 | 0.00079 |
| U10 | 20 | t4c_lambda_0.5 | 32 | 68 | 0.09950 | 0.10192 | 0.00242 |
| U10 | 20 | t4c_lambda_1 | 32 | 68 | 0.09168 | 0.10192 | 0.01024 |
| U10 | 20 | t4c_lambda_2 | 32 | 68 | 0.04227 | 0.10192 | 0.05965 |
| U7 | 5 | oracle_hindsight_score | 8 | 1685 | 0.03132 | 0.03132 | 0.00000 |
| U7 | 5 | t4a_return_per_vol | 8 | 274 | 0.03487 | 0.04196 | 0.00709 |
| U7 | 5 | t4c_lambda_0.25 | 8 | 274 | 0.04147 | 0.04196 | 0.00050 |
| U7 | 5 | t4c_lambda_0.5 | 8 | 274 | 0.03957 | 0.04196 | 0.00240 |
| U7 | 5 | t4c_lambda_1 | 8 | 274 | 0.03313 | 0.04196 | 0.00884 |
| U7 | 5 | t4c_lambda_2 | 8 | 274 | 0.02024 | 0.04196 | 0.02173 |
| U7 | 20 | oracle_hindsight_score | 32 | 421 | 0.06343 | 0.06343 | 0.00000 |
| U7 | 20 | t4a_return_per_vol | 32 | 68 | 0.07550 | 0.08846 | 0.01296 |
| U7 | 20 | t4c_lambda_0.25 | 32 | 68 | 0.08773 | 0.08846 | 0.00074 |
| U7 | 20 | t4c_lambda_0.5 | 32 | 68 | 0.08605 | 0.08846 | 0.00241 |
| U7 | 20 | t4c_lambda_1 | 32 | 68 | 0.08002 | 0.08846 | 0.00845 |
| U7 | 20 | t4c_lambda_2 | 32 | 68 | 0.03909 | 0.08846 | 0.04937 |

## 6. Method and interpretation limits

- Targets are gross close-to-close research labels. No execution price, fees, spread, slippage, market impact, or fill model is included.
- H5/H20 count usable observations, not equal calendar holding periods.
- U10 includes vendor-continuous commodity assumptions; U7 excludes those instruments.
- H3-B risk inputs are expanding walk-forward OOS forecasts and have limited coverage.
- Circular moving-block bootstrap intervals are descriptive and do not establish predictability.
- Overlapping target windows remain dependent; interpret bootstrap and non-overlap sensitivity together.
- This Oracle uses realized future outcomes for hindsight diagnostics. It does not authorize a Selector architecture or source admission.

## 7. Theoretical interpretation

- **T1 — direction:** a binary sign target discards magnitude. Later model evaluation should use genuinely OOS probabilistic metrics (log loss/Brier score) and calibration, not classify the realized Oracle labels in-sample.
- **T2 — relative ranking:** pointwise regression does not automatically optimize cross-sectional ordering. Ranking-specific objectives are a legitimate later challenger; see Poh et al. (2021), [Building Cross-Sectional Systematic Strategies by Learning to Rank](https://doi.org/10.3905/jfds.2021.1.060).
- **T3 — return magnitude:** regression preserves magnitude in log-return units, but a good conditional-mean estimate need not produce the best ordering. Evaluate OOS MAE/RMSE and residual calibration separately from ranking metrics.
- **T4 — risk transformation:** volatility scaling or a volatility penalty changes the economic objective; it is not free alpha. The risk estimate must be point-in-time and evaluated on the matched H3-B-covered sample. See CFA Institute, [The Impact of Volatility Targeting](https://rpc.cfainstitute.org/research/cfa-digest/2019/07/dig-v49-7-2).
- **Redundancy and selection bias:** Gaussian ES from the same sigma is only a constant rescaling, while choosing among many lambdas/targets creates multiple-testing risk. PBO/CSCV can diagnose configuration-selection overfit but cannot replace chronological WF; see Bailey et al. (2017), [The Probability of Backtest Overfitting](https://doi.org/10.21314/JCF.2016.322).

These references motivate distinct target families; they do not establish that any target is forecastable or economically superior in this dataset.

## 8. Source and run configuration

- Target source: data/gm_dataset/global_macro_decision_panel.sqlite
- H3-B source: data/gm_dataset/h3_b_volatility/oos_predictions.csv
- U10: IMOEX, BTCUSDT_SPOT, ETHUSDT_SPOT, NASDAQ100_INDEX, SP500_INDEX, COPPER_FUT_YAHOO, BRENT_FUT_YAHOO, GOLD_FUT_YAHOO, RGBI, CNYRUB_TOM
- U7: IMOEX, BTCUSDT_SPOT, ETHUSDT_SPOT, NASDAQ100_INDEX, SP500_INDEX, RGBI, CNYRUB_TOM
- Risk model: EWMA_0_94, expanding OOS
- T4c lambda grid: [0.25, 0.5, 1.0, 2.0]

## 9. Final target decision

This is the final Stage II hindsight comparison. It reads only the saved row-level Oracle panel; it does not reload SQLite, recompute H3-B, fit a model, or run OOS forecasting.

**Primary target: T2, cross-sectional ranking/tercile target.** No T4 risk transformation clears the predeclared risk-overlay gate: a Holm-significant improvement in 5% lower-tail expected shortfall in every U10/U7 × H5/H20 cell without statistically significant expectancy deterioration. T3 remains the continuous return-magnitude auxiliary target; T1 remains a direction auxiliary label. T4 remains available as a separate risk input, but no tested T4 score is promoted as the default overlay.

### Decision rule

- All T2/T4 comparisons use the same H3-B-covered instruments on the same dates, separately for U10/U7 and H5/H20.
- Each method selects an equal-weight top tercile. T2 is the realized-return top-tercile hindsight reference; T4a/T4c rank the same cross-section by their risk-transformed scores.
- The paired endpoints are mean gross log return, share of negative date-level basket returns, and 5% lower-tail expected shortfall. Inference uses circular moving-block bootstrap over paired dates; Holm correction spans every T4 candidate across all four robustness cells, separately by endpoint.
- T2 remains the primary ranking target: its realized top tercile is a hindsight ceiling, so it must not be treated as an achievable model or strategy. A T4 score is retained as a risk overlay only if 5% ES improves significantly (Holm-adjusted p < 0.05) in every U10/U7 × H5/H20 cell and no cell shows a statistically significant expectancy deterioration. Otherwise no T4 score is promoted as the default overlay.

### Common-sample portfolio diagnostics

| universe | horizon | method | n_dates | mean_log_return | loss_share_pct | p05_log_return | es05_log_return | downside_deviation | worst_date_log_return |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U10 | 5 | T2_REALIZED_TOP_TERCILE | 1553 | 0.03330 | 6.43915 | -0.00179 | -0.01103 | 0.00328 | -0.04250 |
| U10 | 5 | t4a_return_per_vol | 1553 | 0.03097 | 7.53381 | -0.00433 | -0.01685 | 0.00468 | -0.07094 |
| U10 | 5 | t4c_lambda_0.25 | 1553 | 0.03280 | 6.82550 | -0.00200 | -0.01160 | 0.00337 | -0.04345 |
| U10 | 5 | t4c_lambda_0.5 | 1553 | 0.03150 | 7.79137 | -0.00340 | -0.01286 | 0.00371 | -0.04578 |
| U10 | 5 | t4c_lambda_1 | 1553 | 0.02757 | 9.85190 | -0.00562 | -0.01600 | 0.00433 | -0.05177 |
| U10 | 5 | t4c_lambda_2 | 1553 | 0.01861 | 14.87444 | -0.00858 | -0.01985 | 0.00528 | -0.06764 |
| U10 | 20 | T2_REALIZED_TOP_TERCILE | 1537 | 0.07328 | 5.13988 | -0.00044 | -0.01960 | 0.00594 | -0.06984 |
| U10 | 20 | t4a_return_per_vol | 1537 | 0.06899 | 5.79050 | -0.00407 | -0.03088 | 0.00898 | -0.10715 |
| U10 | 20 | t4c_lambda_0.25 | 1537 | 0.07241 | 5.46519 | -0.00107 | -0.02070 | 0.00613 | -0.07093 |
| U10 | 20 | t4c_lambda_0.5 | 1537 | 0.07023 | 6.05075 | -0.00398 | -0.02370 | 0.00663 | -0.07093 |
| U10 | 20 | t4c_lambda_1 | 1537 | 0.06246 | 7.48211 | -0.00962 | -0.03062 | 0.00784 | -0.08014 |
| U10 | 20 | t4c_lambda_2 | 1537 | 0.04542 | 12.16656 | -0.01974 | -0.04059 | 0.01014 | -0.08102 |
| U7 | 5 | T2_REALIZED_TOP_TERCILE | 1552 | 0.03085 | 11.72680 | -0.00791 | -0.01881 | 0.00502 | -0.05532 |
| U7 | 5 | t4a_return_per_vol | 1552 | 0.02801 | 13.20876 | -0.01227 | -0.02827 | 0.00743 | -0.08187 |
| U7 | 5 | t4c_lambda_0.25 | 1552 | 0.03029 | 12.30670 | -0.00817 | -0.01946 | 0.00518 | -0.05532 |
| U7 | 5 | t4c_lambda_0.5 | 1552 | 0.02883 | 13.53093 | -0.00881 | -0.02093 | 0.00551 | -0.05532 |
| U7 | 5 | t4c_lambda_1 | 1552 | 0.02469 | 16.55928 | -0.01190 | -0.02338 | 0.00619 | -0.06001 |
| U7 | 5 | t4c_lambda_2 | 1552 | 0.01604 | 22.10052 | -0.01447 | -0.02687 | 0.00713 | -0.06001 |
| U7 | 20 | T2_REALIZED_TOP_TERCILE | 1536 | 0.06890 | 11.65365 | -0.02176 | -0.03458 | 0.00874 | -0.07281 |
| U7 | 20 | t4a_return_per_vol | 1536 | 0.06280 | 12.95573 | -0.03446 | -0.06054 | 0.01546 | -0.15411 |
| U7 | 20 | t4c_lambda_0.25 | 1536 | 0.06783 | 12.23958 | -0.02275 | -0.03590 | 0.00912 | -0.07281 |
| U7 | 20 | t4c_lambda_0.5 | 1536 | 0.06540 | 13.41146 | -0.02447 | -0.03872 | 0.00991 | -0.07924 |
| U7 | 20 | t4c_lambda_1 | 1536 | 0.05742 | 15.36458 | -0.02772 | -0.04539 | 0.01180 | -0.09633 |
| U7 | 20 | t4c_lambda_2 | 1536 | 0.03980 | 18.42448 | -0.03361 | -0.04955 | 0.01319 | -0.09633 |

Returns are decimal log-return units. These are date-level hindsight selection diagnostics, not realized strategy PnL: all candidate labels use future outcomes, target windows overlap, and execution costs are absent.

### Paired differences versus T2

| universe | horizon | candidate | metric | difference_candidate_minus_t2 | ci_low | ci_high | p_value | p_holm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U10 | 5 | t4a_return_per_vol | mean_log_return_diff | -0.00233 | -0.00273 | -0.00198 | 0.00050 | 0.01000 |
| U10 | 5 | t4a_return_per_vol | loss_share_pct_diff | 1.09466 | 0.57952 | 1.73857 | 0.00150 | 0.01199 |
| U10 | 5 | t4a_return_per_vol | es05_log_return_diff | -0.00582 | -0.00760 | -0.00396 | 0.00050 | 0.01000 |
| U10 | 5 | t4c_lambda_0.25 | mean_log_return_diff | -0.00050 | -0.00058 | -0.00043 | 0.00050 | 0.01000 |
| U10 | 5 | t4c_lambda_0.25 | loss_share_pct_diff | 0.38635 | 0.06439 | 0.70831 | 0.02899 | 0.07996 |
| U10 | 5 | t4c_lambda_0.25 | es05_log_return_diff | -0.00057 | -0.00092 | -0.00017 | 0.00500 | 0.02499 |
| U10 | 5 | t4c_lambda_0.5 | mean_log_return_diff | -0.00180 | -0.00201 | -0.00161 | 0.00050 | 0.01000 |
| U10 | 5 | t4c_lambda_0.5 | loss_share_pct_diff | 1.35222 | 0.77270 | 2.06053 | 0.00100 | 0.01099 |
| U10 | 5 | t4c_lambda_0.5 | es05_log_return_diff | -0.00183 | -0.00265 | -0.00111 | 0.00050 | 0.01000 |
| U10 | 5 | t4c_lambda_1 | mean_log_return_diff | -0.00573 | -0.00626 | -0.00526 | 0.00050 | 0.01000 |
| U10 | 5 | t4c_lambda_1 | loss_share_pct_diff | 3.41275 | 2.38249 | 4.57180 | 0.00050 | 0.01000 |
| U10 | 5 | t4c_lambda_1 | es05_log_return_diff | -0.00497 | -0.00692 | -0.00331 | 0.00050 | 0.01000 |
| U10 | 5 | t4c_lambda_2 | mean_log_return_diff | -0.01469 | -0.01598 | -0.01345 | 0.00050 | 0.01000 |
| U10 | 5 | t4c_lambda_2 | loss_share_pct_diff | 8.43529 | 6.43915 | 10.49581 | 0.00050 | 0.01000 |
| U10 | 5 | t4c_lambda_2 | es05_log_return_diff | -0.00882 | -0.01150 | -0.00628 | 0.00050 | 0.01000 |
| U10 | 20 | t4a_return_per_vol | mean_log_return_diff | -0.00430 | -0.00523 | -0.00345 | 0.00050 | 0.01000 |
| U10 | 20 | t4a_return_per_vol | loss_share_pct_diff | 0.65062 | 0.19519 | 1.30124 | 0.02499 | 0.07996 |
| U10 | 20 | t4a_return_per_vol | es05_log_return_diff | -0.01128 | -0.01749 | -0.00508 | 0.00100 | 0.01000 |
| U10 | 20 | t4c_lambda_0.25 | mean_log_return_diff | -0.00088 | -0.00111 | -0.00068 | 0.00050 | 0.01000 |
| U10 | 20 | t4c_lambda_0.25 | loss_share_pct_diff | 0.32531 | 0.00000 | 0.71568 | 0.07996 | 0.07996 |
| U10 | 20 | t4c_lambda_0.25 | es05_log_return_diff | -0.00110 | -0.00207 | -0.00020 | 0.02099 | 0.02499 |
| U10 | 20 | t4c_lambda_0.5 | mean_log_return_diff | -0.00305 | -0.00366 | -0.00249 | 0.00050 | 0.01000 |
| U10 | 20 | t4c_lambda_0.5 | loss_share_pct_diff | 0.91087 | 0.32531 | 1.62655 | 0.01199 | 0.05997 |
| U10 | 20 | t4c_lambda_0.5 | es05_log_return_diff | -0.00409 | -0.00710 | -0.00140 | 0.00500 | 0.02499 |
| U10 | 20 | t4c_lambda_1 | mean_log_return_diff | -0.01082 | -0.01272 | -0.00909 | 0.00050 | 0.01000 |
| U10 | 20 | t4c_lambda_1 | loss_share_pct_diff | 2.34223 | 1.23617 | 3.64346 | 0.00050 | 0.01000 |
| U10 | 20 | t4c_lambda_1 | es05_log_return_diff | -0.01102 | -0.01819 | -0.00488 | 0.00150 | 0.01049 |
| U10 | 20 | t4c_lambda_2 | mean_log_return_diff | -0.02786 | -0.03238 | -0.02377 | 0.00050 | 0.01000 |
| U10 | 20 | t4c_lambda_2 | loss_share_pct_diff | 7.02668 | 4.29408 | 10.14964 | 0.00050 | 0.01000 |
| U10 | 20 | t4c_lambda_2 | es05_log_return_diff | -0.02099 | -0.03411 | -0.00970 | 0.00200 | 0.01199 |
| U7 | 5 | t4a_return_per_vol | mean_log_return_diff | -0.00284 | -0.00330 | -0.00240 | 0.00050 | 0.01000 |
| U7 | 5 | t4a_return_per_vol | loss_share_pct_diff | 1.48196 | 0.83763 | 2.19072 | 0.00050 | 0.01000 |
| U7 | 5 | t4a_return_per_vol | es05_log_return_diff | -0.00946 | -0.01263 | -0.00638 | 0.00050 | 0.01000 |
| U7 | 5 | t4c_lambda_0.25 | mean_log_return_diff | -0.00056 | -0.00066 | -0.00047 | 0.00050 | 0.01000 |
| U7 | 5 | t4c_lambda_0.25 | loss_share_pct_diff | 0.57990 | 0.19330 | 1.09536 | 0.00650 | 0.03898 |
| U7 | 5 | t4c_lambda_0.25 | es05_log_return_diff | -0.00065 | -0.00111 | -0.00019 | 0.00600 | 0.02499 |
| U7 | 5 | t4c_lambda_0.5 | mean_log_return_diff | -0.00202 | -0.00229 | -0.00177 | 0.00050 | 0.01000 |
| U7 | 5 | t4c_lambda_0.5 | loss_share_pct_diff | 1.80412 | 1.09536 | 2.64175 | 0.00050 | 0.01000 |
| U7 | 5 | t4c_lambda_0.5 | es05_log_return_diff | -0.00211 | -0.00319 | -0.00114 | 0.00050 | 0.01000 |
| U7 | 5 | t4c_lambda_1 | mean_log_return_diff | -0.00616 | -0.00680 | -0.00552 | 0.00050 | 0.01000 |
| U7 | 5 | t4c_lambda_1 | loss_share_pct_diff | 4.83247 | 3.54381 | 6.18718 | 0.00050 | 0.01000 |
| U7 | 5 | t4c_lambda_1 | es05_log_return_diff | -0.00457 | -0.00643 | -0.00304 | 0.00050 | 0.01000 |
| U7 | 5 | t4c_lambda_2 | mean_log_return_diff | -0.01481 | -0.01644 | -0.01337 | 0.00050 | 0.01000 |
| U7 | 5 | t4c_lambda_2 | loss_share_pct_diff | 10.37371 | 8.37629 | 12.62887 | 0.00050 | 0.01000 |
| U7 | 5 | t4c_lambda_2 | es05_log_return_diff | -0.00805 | -0.01056 | -0.00544 | 0.00050 | 0.01000 |
| U7 | 20 | t4a_return_per_vol | mean_log_return_diff | -0.00609 | -0.00750 | -0.00472 | 0.00050 | 0.01000 |
| U7 | 20 | t4a_return_per_vol | loss_share_pct_diff | 1.30208 | 0.45573 | 2.47396 | 0.01999 | 0.07996 |
| U7 | 20 | t4a_return_per_vol | es05_log_return_diff | -0.02596 | -0.03562 | -0.01453 | 0.00050 | 0.01000 |
| U7 | 20 | t4c_lambda_0.25 | mean_log_return_diff | -0.00107 | -0.00131 | -0.00086 | 0.00050 | 0.01000 |
| U7 | 20 | t4c_lambda_0.25 | loss_share_pct_diff | 0.58594 | 0.26042 | 1.04167 | 0.00550 | 0.03848 |
| U7 | 20 | t4c_lambda_0.25 | es05_log_return_diff | -0.00132 | -0.00231 | -0.00049 | 0.00550 | 0.02499 |
| U7 | 20 | t4c_lambda_0.5 | mean_log_return_diff | -0.00350 | -0.00419 | -0.00287 | 0.00050 | 0.01000 |
| U7 | 20 | t4c_lambda_0.5 | loss_share_pct_diff | 1.75781 | 0.97656 | 2.60417 | 0.00100 | 0.01099 |
| U7 | 20 | t4c_lambda_0.5 | es05_log_return_diff | -0.00414 | -0.00635 | -0.00218 | 0.00050 | 0.01000 |
| U7 | 20 | t4c_lambda_1 | mean_log_return_diff | -0.01148 | -0.01429 | -0.00921 | 0.00050 | 0.01000 |
| U7 | 20 | t4c_lambda_1 | loss_share_pct_diff | 3.71094 | 2.01823 | 5.66569 | 0.00100 | 0.01099 |
| U7 | 20 | t4c_lambda_1 | es05_log_return_diff | -0.01081 | -0.01668 | -0.00448 | 0.00050 | 0.01000 |
| U7 | 20 | t4c_lambda_2 | mean_log_return_diff | -0.02910 | -0.03509 | -0.02380 | 0.00050 | 0.01000 |
| U7 | 20 | t4c_lambda_2 | loss_share_pct_diff | 6.77083 | 4.49056 | 9.44173 | 0.00050 | 0.01000 |
| U7 | 20 | t4c_lambda_2 | es05_log_return_diff | -0.01497 | -0.02250 | -0.00684 | 0.00050 | 0.01000 |

Positive mean-return difference is better. Positive ES5 difference means a less severe lower tail. Negative loss-share difference means fewer negative selected baskets. Confidence intervals and adjusted p-values, not raw point estimates, govern the decision. The overlay gate's absence of a significant expectancy decline is not a formal non-inferiority/equivalence test.

### Final target roles

- **T2 primary:** cross-sectional relative-ranking target, aligned with the Selector's choice problem.
- **T3 auxiliary:** continuous log-return magnitude target; useful as a joint regression head or diagnostic, not a substitute for ranking.
- **T1 auxiliary:** direction label; useful only as a separate probabilistic head, with exact-zero handling.
- **T4 separate risk layer:** optional risk-aware score/constraint, promoted only if the paired risk-overlay gate is cleared; it never replaces T2 as the ranking target.
- **T4b excluded:** Gaussian ES from the same EWMA sigma is a constant rescaling of T4a.

This closes target-definition selection at the Oracle level only. It does not establish predictive skill. Forecastability of the frozen T2 target and any auxiliary heads is a later, separate model-evaluation question.
