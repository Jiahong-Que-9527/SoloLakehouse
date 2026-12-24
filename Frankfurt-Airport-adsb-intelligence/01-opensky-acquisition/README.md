# 01 · OpenSky Acquisition

**Runtime:** WSL Ubuntu (uses `fcntl`; Linux/WSL only). Data stays on this machine, backed up to a second disk.

Build a reliable, reproducible tool that collects two years of OpenSky state
vectors for a 75 km region around `EDDF` and keeps them as a traceable Parquet
dataset. The deliverable is the tool plus the dataset, ready for later
lakehouse ETL. It is not a cloud deployment.

## Status (2026-11-25)

Gate G0 has passed. Milestones M0 to M2 are done and are on `main`
(pull requests #123 to #125). Batches **b01 (2026-10)** through **b60 (2021-11)**
are accepted and backed up. b01 through b12 completed the twelve-month cut
line from 2025-11 through 2026-10. b24 finishes the original two-year window.
b25 through b36 finish the first-year cut of the five-year extension
(three years on disk, Nov 2023 through Oct 2026). b37 through b48 finish
the second cut (four years, Nov 2022 through Oct 2026). b49 through b60
finish the third cut (five years on disk, Nov 2021 through Oct 2026).
Monthly collection is complete.

**M4 and M5 are done (2026-11-25).** The full-dataset `verify` re-hashed all
35,086 committed files (96.8 GB) with 0 problems; the restore test recovered
b07, b47 and b48 from the external backup drive with 0 mismatches; the dataset summary, the
manifest Parquet export, the dataset contract and the DuckDB catalog are
written under `metadata/datasets/`. The dataset is signed off — see the
[dataset summary](docs/dataset-summary.md). The two-year window holds
4.60 billion state-vector rows (88.3 GB) and 1.66 million flights
(8.5 GB) across 28,842 and 9,476 unique aircraft. Every non-complete unit
is a documented source gap; there are no pending and no failed hours or
days. Remaining follow-ups are optional: incremental collection for hours
older than 48 h (needs unattended login) and, if ever needed, the
`rebuild-state` recovery helper.

Collected data is local, under `$SLH_DATA_ROOT`, and is not in
git.

- State vectors, `eddf_r75km` v1: all hours of 2026-10 through 2021-11.
- Flights, `eddf_flights` v1: 2026-10-01 through 2026-11-01, and all of
  2026-09 through 2021-11.
- Batch b01: 109,641,931 state-vector rows, 2.13 GB, 40,844 flights. Validation
  outcome `review` for six early-morning hours after the 2026-10-25 clock
  change; every hour is complete. Accepted and published.
  Report: `reports/batches/b01/report.md`.
- Batch b02: 121,955,581 state-vector rows, 2.33 GB, 40,596 flights. Validation
  outcome `passed` (744/744 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b02/report.md`.
- Batch b03: 89,882,973 state-vector rows, 1.53 GB, 26,637 flights. Validation
  outcome `passed` (714 complete hours, 30 `source_gap` hours, 0 problems,
  0 anomalies). Flight days 2026-01-02, 2026-01-03 and 2026-01-24 are
  `source_gap`: each flights partition is empty because a documented gap
  overlaps that day. Accepted and published (`copied: 1519`, `checked: 742`).
  Report: `reports/batches/b03/report.md`.
- Batch b04: 102,748,798 state-vector rows, 1.95 GB, 33,852 flights. Validation
  outcome `passed` (720/720 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1502`, `checked: 750`).
  Report: `reports/batches/b04/report.md`.
- Batch b05: 120,648,884 state-vector rows, 2.26 GB, 39,580 flights. Validation
  outcome `passed` (720/720 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1502`, `checked: 750`).
  Report: `reports/batches/b05/report.md`.
- Batch b06: 121,391,958 state-vector rows, 2.26 GB, 40,021 flights. Validation
  outcome `passed` (744/744 hours, 0 problems, 0 anomalies). The processing
  change is flagged on 2026-08-13T12, 2026-08-14T08, and flight days 2026-08-13
  and 2026-08-14; those records stay `complete`. Accepted and published
  (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b06/report.md`.
- Batch b07: 113,094,102 state-vector rows, 2.15 GB, 38,682 flights. Validation
  outcome `passed` (720/720 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1502`, `checked: 750`).
  Report: `reports/batches/b07/report.md`.
- Batch b08: 115,582,748 state-vector rows, 2.18 GB, 40,416 flights. Validation
  outcome `passed` (741 complete hours, 2 `source_gap` hours, 1 `empty` hour,
  0 problems, 0 anomalies). `2026-05-22T08` and `2026-05-24T22` are global
  holes that are not on the OpenSky known-gaps page. `2026-05-25T21` is empty
  inside the EDDF box. Accepted and published (`copied: 1549`, `checked: 772`).
  Report: `reports/batches/b08/report.md`.
- Batch b09: 102,717,025 state-vector rows, 1.85 GB, 33,987 flights. Validation
  outcome `review` for two populated 01:00 UTC hours, 2026-03-13 (1,548 rows)
  and 2026-03-17 (1,292 rows). Every hour is complete. Accepted and published
  (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b09/report.md`.
- Batch b10: 84,895,854 state-vector rows, 1.51 GB, 28,405 flights. Validation
  outcome `review` for two populated hours on 2026-02-18, 01:00 (2,400 rows)
  and 02:00 (2,603 rows). Every hour is complete. Accepted and published
  (`copied: 1402`, `checked: 700`).
  Report: `reports/batches/b10/report.md`.
- Batch b11: 99,472,643 state-vector rows, 1.80 GB, 33,863 flights. Validation
  outcome `passed` (744/744 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b11/report.md`.
- Batch b12: 103,472,219 state-vector rows, 1.85 GB, 35,562 flights. Validation
  outcome `review` for one populated midnight hour, 2025-11-25T00 (4,670 rows
  against a Tuesday 00:00 median of 35,292). Every hour is complete. Accepted
  and published (`copied: 1502`, `checked: 750`). This batch finishes the
  twelve-month cut line.
  Report: `reports/batches/b12/report.md`.
- Batch b13: 120,362,843 state-vector rows, 2.23 GB, 41,349 flights. Validation
  outcome `passed` (744/744 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b13/report.md`.
- Batch b14: 123,070,660 state-vector rows, 2.28 GB, 41,225 flights. Validation
  outcome `passed` (720/720 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1502`, `checked: 750`).
  Report: `reports/batches/b14/report.md`.
- Batch b15: 119,685,125 state-vector rows, 2.34 GB, 42,224 flights. Validation
  outcome `passed` (744/744 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b15/report.md`.
- Batch b16: 109,673,473 state-vector rows, 2.21 GB, 41,821 flights. Validation
  outcome `passed` (744/744 hours, 0 problems, 0 anomalies). The benchmark day
  2025-07-15 was already committed and was skipped. Accepted and published
  (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b16/report.md`.
- Batch b17: 102,202,707 state-vector rows, 2.11 GB, 40,588 flights. Validation
  outcome `passed` (720/720 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1502`, `checked: 750`).
  Report: `reports/batches/b17/report.md`.
- Batch b18: 110,414,775 state-vector rows, 2.11 GB, 38,658 flights. Validation
  outcome `passed` (744/744 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b18/report.md`.
- Batch b19: 106,737,212 state-vector rows, 1.98 GB, 35,918 flights. Validation
  outcome `passed` (720/720 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1502`, `checked: 750`).
  Report: `reports/batches/b19/report.md`.
- Batch b20: 94,835,855 state-vector rows, 1.83 GB, 34,604 flights. Validation
  outcome `passed` (744/744 hours, 0 problems, 0 anomalies). 2025-03-10 is a
  thin but complete day: 1,470,301 state-vector rows and 113 flights. Accepted
  and published (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b20/report.md`.
- Batch b21: 76,460,404 state-vector rows, 1.51 GB, 29,561 flights. Validation
  outcome `review` for one populated early-morning hour, 2025-02-08T01 (1,094
  rows against a Saturday 01:00 median of 4,412). Every hour is complete.
  Accepted and published (`copied: 1402`, `checked: 700`).
  Report: `reports/batches/b21/report.md`.
- Batch b22: 75,211,438 state-vector rows, 1.53 GB, 30,174 flights. Validation
  outcome `review` for one populated early-morning hour, 2025-01-08T01 (501
  rows against a Wednesday 01:00 median of 2,741). Every hour is complete. The
  benchmark day 2025-01-15 was already committed and was skipped. Accepted and
  published (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b22/report.md`.
- Batch b23: 76,273,462 state-vector rows, 1.54 GB, 32,449 flights. Validation
  outcome `passed` (744/744 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b23/report.md`.
- Batch b24: 79,196,910 state-vector rows, 1.62 GB, 34,142 flights. Validation
  outcome `passed` (720/720 hours, 0 problems, 0 anomalies). The benchmark day
  2024-11-15 was already committed and was skipped. Accepted and published
  (`copied: 1502`, `checked: 750`). This batch finishes the two-year window.
  Report: `reports/batches/b24/report.md`.
- Batch b25: 103,257,913 state-vector rows, 2.05 GB, 37,197 flights. Validation
  outcome `review` for one populated early-morning hour, 2024-10-31T02 (5,683
  rows against a Thursday 02:00 median of 22,805). 2024-10-19 has 6,346,542
  rows and 837 flights; the day stays under the Parquet, query-time and scan
  limits and was accepted on review. Accepted and published
  (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b25/report.md`.
- Batch b26: 102,662,366 state-vector rows, 2.08 GB, 39,219 flights. Validation
  outcome `passed` (720/720 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1502`, `checked: 750`).
  Report: `reports/batches/b26/report.md`.
- Batch b27: 102,590,636 state-vector rows, 2.12 GB, 39,699 flights. Validation
  outcome `passed` (744/744 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b27/report.md`.
- Batch b28: 104,000,793 state-vector rows, 2.15 GB, 39,625 flights. Validation
  outcome `passed` (744/744 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b28/report.md`.
- Batch b29: 102,027,738 state-vector rows, 2.09 GB, 37,438 flights. Validation
  outcome `passed` (720/720 hours, 0 problems, 0 anomalies). 2024-06-26 has
  8,621,015 rows, 118 MB and 190 flights; the extra rows are other aircraft
  inside the box. Accepted and published (`copied: 1502`, `checked: 750`).
  Report: `reports/batches/b29/report.md`.
- Batch b30: 95,807,540 state-vector rows, 1.97 GB, 37,443 flights. Validation
  outcome `review` for one populated hour immediately before the documented
  gap, 2024-05-20T09 (17,912 rows against a Monday 09:00 median of 179,437).
  19 hours are `source_gap` (2024-05-20T10 through 2024-05-21T04). Flight
  days 2024-05-20 and 2024-05-21 are complete with 343 and 819 flights.
  Accepted and published (`copied: 1533`, `checked: 756`).
  Report: `reports/batches/b30/report.md`.
- Batch b31: 95,095,454 state-vector rows, 1.92 GB, 36,856 flights. Validation
  outcome `passed` (720/720 hours, 0 problems, 0 anomalies). Accepted and
  published (`copied: 1502`, `checked: 750`).
  Report: `reports/batches/b31/report.md`.
- Batch b32: 92,374,398 state-vector rows, 1.75 GB, 33,171 flights. Validation
  outcome `review` for one populated early-morning hour, 2024-03-14T01 (1,257
  rows against a Thursday 01:00 median of 5,772). Every hour is complete.
  Accepted and published (`copied: 1552`, `checked: 775`).
  Report: `reports/batches/b32/report.md`.
- Batch b33: 82,715,394 state-vector rows, 1.54 GB, 29,484 flights. Validation
  outcome `passed` (696/696 hours, 0 problems, 0 anomalies). Leap day
  2024-02-29 is complete. Accepted and published (`copied: 1452`, `checked: 725`).
  Report: `reports/batches/b33/report.md`.
- Batch b34: 83,675,860 state-vector rows, 1.55 GB, 30,192 flights. Validation
  outcome `review` for one populated early-morning hour, 2024-01-11T01 (267
  rows against a Thursday 01:00 median of 4,973). 2024-01-22T09 is `source_gap`
  (global hour empty, neighbours present, not on the OpenSky page). Accepted
  and published (`copied: 1551`, `checked: 774`).
  Report: `reports/batches/b34/report.md`.
- Batch b35: 75,912,627 state-vector rows, 1.43 GB, 28,772 flights. Validation
  outcome `review` for three populated hours: 2023-12-05T03 after the gap
  (1,504 vs Tuesday 03:00 median 17,797), 2023-12-07T01 (907 vs 3,850) and
  2023-12-16T02 (683 vs 4,761). 67 hours are `source_gap` (2023-12-02T08
  through 2023-12-05T02). Flight days 2023-12-03, 2023-12-04 and 2023-12-05
  are `source_gap`. Accepted and published (`copied: 1482`, `checked: 705`).
  Report: `reports/batches/b35/report.md`.
- Batch b36: 88,573,039 state-vector rows, 1.53 GB, 34,084 flights. Validation
  outcome `review` for two populated hours: 2023-11-20T00 before a gap
  (1,764 vs Monday 00:00 median 9,383) and 2023-11-22T01 (508 vs 2,379).
  4 hours are `source_gap` (2023-11-15T06, 2023-11-16T07, 2023-11-20T01,
  2023-11-20T02); the other documented gap hours had a global partition and
  committed complete. All 30 flight days are complete. Sample reconcile of
  2023-11-10 matched 24/24. Accepted and published (`copied: 1498`,
  `checked: 746`). Report: `reports/batches/b36/report.md`.
- Batch b37: 91,785,144 state-vector rows, 1.62 GB, 33,995 flights. Validation
  outcome `review` for 41 thin hours that match the source: 2023-10-12T23,
  nearly all of 2023-10-13 (174,777 rows and 78 flights vs ~3 million / ~1,200
  on neighbouring days), 2023-10-14T00–T13, and 2023-10-23T19–22. Two hours
  are empty (`2023-10-13T23`, `2023-10-14T01`). All 31 flight days are
  complete. Sample reconcile of 2023-10-05 matched 24/24; thin hours
  2023-10-13T12, 2023-10-13T23 and 2023-10-23T20 also matched. Accepted and
  published (`copied: 1550`, `checked: 773`).
  Report: `reports/batches/b37/report.md`.
- Batch b38: 110,932,377 state-vector rows, 1.95 GB, 38,854 flights.
  Validation outcome `passed` (720/720 hours, 0 problems, 0 anomalies).
  Sample reconcile of 2023-09-10 matched 24/24. Accepted and published
  (`copied: 1502`, `checked: 750`). Report: `reports/batches/b38/report.md`.
- Batch b39: 105,750,767 state-vector rows, 1.94 GB, 39,330 flights.
  Validation outcome `passed` (744/744 hours, 0 problems, 0 anomalies).
  Sample reconcile of 2023-08-10 matched 24/24. Accepted and published
  (`copied: 1552`, `checked: 775`). Report: `reports/batches/b39/report.md`.
- Batch b40: 108,601,864 state-vector rows, 2.00 GB, 39,360 flights.
  Validation outcome `passed` (744/744 hours, 0 problems, 0 anomalies).
  Sample reconcile of 2023-07-10 matched 24/24. Accepted and published
  (`copied: 1552`, `checked: 775`). Report: `reports/batches/b40/report.md`.
- Batch b41: 103,478,172 state-vector rows, 1.91 GB, 36,804 flights.
  Validation outcome `review` for 2023-06-21T12 (39,140 vs Wednesday 12:00
  median 196,967) immediately before a 9-hour source gap
  (`2023-06-21T13` through `T21`). That day has 624 flights and 1.68 million
  rows vs ~1,200 / ~3.5 million on neighbouring days. All 30 flight days are
  complete. Sample reconcile of 2023-06-10 matched 24/24; T12 and T13 also
  matched the source. Accepted and published (`copied: 1493`, `checked: 741`).
  Report: `reports/batches/b41/report.md`.
- Batch b42: 104,960,659 state-vector rows, 1.88 GB, 35,640 flights.
  Validation outcome `passed` (744/744 hours, 0 problems, 0 anomalies).
  Sample reconcile of 2023-05-10 matched 24/24. Accepted and published
  (`copied: 1552`, `checked: 775`). Report: `reports/batches/b42/report.md`.
- Batch b43: 94,357,799 state-vector rows, 1.80 GB, 34,894 flights.
  Validation outcome `passed` (720/720 hours, 0 problems, 0 anomalies).
  Sample reconcile of 2023-04-10 matched 24/24. Accepted and published
  (`copied: 1502`, `checked: 750`). Report: `reports/batches/b43/report.md`.
- Batch b44: 88,920,876 state-vector rows, 1.69 GB, 31,395 flights.
  Validation outcome `review` for two populated hours that match the source:
  2023-03-15T02 (4,186 rows vs median 17,172) and 2023-03-27T03 (4,350 vs
  19,097). 2023-03-27 is thin in the source (1.17 million rows and 65 flights
  vs ~3 million / ~1,000 on neighbouring days). All 31 flight days are
  complete. Sample reconcile of 2023-03-10 matched 24/24; 2023-03-15T02 and
  all 24 hours of 2023-03-27 also matched. Accepted and published
  (`copied: 1552`, `checked: 775`). Report: `reports/batches/b44/report.md`.
- Batch b45: 82,945,644 state-vector rows, 1.50 GB, 26,284 flights.
  Validation outcome `passed` (672/672 hours, 0 problems, 0 anomalies).
  2023-02-17 is thin in the source (1.31 million rows and 13 flights vs
  ~3 million / ~1,000 on neighbouring days) and matched 24/24. Sample
  reconcile of 2023-02-10 matched 24/24. Hour `2023-02-26T02` timed out once
  and committed on resume. Accepted and published (`copied: 1402`,
  `checked: 700`). Report: `reports/batches/b45/report.md`.
- Batch b46: 72,953,873 state-vector rows, 1.31 GB, 25,981 flights.
  Validation outcome `review` (662 complete hours, 82 `source_gap` hours,
  35 thin populated hours around 2023-01-18 to 2023-01-20). Extra unpublished
  gaps probed globally: `2023-01-02T22`, `2023-01-11T23–12T15`, and
  `2023-01-12T16–14T22`, with a one-hour island at `2023-01-12T15`. Sample
  reconcile of 2023-01-10 matched 24/24; `2023-01-12T15`, `2023-01-18T11` and
  `2023-01-19T12` also matched. Accepted and published (`copied: 1470`,
  `checked: 693`). Report: `reports/batches/b46/report.md`.
- Batch b47: 27,807,306 state-vector rows, 0.50 GB, 11,763 flights.
  Validation outcome `passed` (276 complete hours, 468 `source_gap` hours,
  0 problems, 0 anomalies). Unpublished empty stretches cover most of
  1–19 December, with islands at `2022-12-12T10`, `14T17`, `14T21` and
  `20T00`, then continuous data from `2022-12-20T16` through month end.
  Sample reconcile of 2022-12-25 matched 24/24; `2022-12-12T10` also
  matched. Accepted and published (`copied: 1071`, `checked: 294`).
  Report: `reports/batches/b47/report.md`.
- Batch b48: 36,372 state-vector rows, 0.0007 GB, 4,277 flights.
  Validation outcome `passed` (1 complete hour, 719 `source_gap` hours,
  0 problems, 0 anomalies). Hourly global probes found one island at
  `2022-11-04T22` (36,372 rows in the EDDF box); the rest of the month is
  an empty `state_vectors_data4` partition. Eight flight days still have
  EDDF rows (2, 3, 8, 9, 17, 18, 22, 23 November). Sample reconcile of
  `2022-11-04T21–23` matched 3/3. Accepted and published (`copied: 761`,
  `checked: 9`). Report: `reports/batches/b48/report.md`.
- Batch b49: 0 state-vector rows, 0 GB, 0 flights.
  Validation outcome `passed` (0 complete hours, 744 `source_gap` hours,
  0 problems, 0 anomalies). Hourly global probes found no
  `state_vectors_data4` partition in October 2022. All 31 flight days are
  `source_gap`. Sample reconcile of 2022-10-15 matched 24/24. Accepted and
  published (`copied: 777`, `checked: 0`). Report:
  `reports/batches/b49/report.md`.
- Batch b50: 0 state-vector rows, 0 GB, 0 flights.
  Validation outcome `passed` (0 complete hours, 720 `source_gap` hours,
  0 problems, 0 anomalies). Hourly global probes found no
  `state_vectors_data4` partition in September 2022. All 30 flight days are
  `source_gap`. Sample reconcile of 2022-09-15 matched 24/24. Accepted and
  published (`copied: 752`, `checked: 0`). Report:
  `reports/batches/b50/report.md`.
- Batch b51: 188,924 state-vector rows, 0.0034 GB, 1,166 flights.
  Validation outcome `passed` (1 complete hour, 743 `source_gap` hours,
  0 problems, 0 anomalies). Hourly global probes found one island at
  `2022-08-12T05` (188,924 rows in the EDDF box). Two flight days still have
  EDDF rows (30 and 31 August). Sample reconcile of `2022-08-12T04–06`
  matched 3/3. Accepted and published (`copied: 780`, `checked: 3`). Report:
  `reports/batches/b51/report.md`.
- Batch b52: 0 state-vector rows, 0 GB, 1,155 flights.
  Validation outcome `passed` (0 complete hours, 744 `source_gap` hours,
  0 problems, 0 anomalies). Hourly global probes found no
  `state_vectors_data4` partition in July 2022. Two flight days still have
  EDDF rows (6 and 7 July). Sample reconcile of 2022-07-15 matched 24/24.
  Accepted and published (`copied: 779`, `checked: 2`). Report:
  `reports/batches/b52/report.md`.
- Batch b53: 0 state-vector rows, 0 GB, 0 flights.
  Validation outcome `passed` (0 complete hours, 720 `source_gap` hours,
  0 problems, 0 anomalies). Hourly global probes found no
  `state_vectors_data4` partition in June 2022. All 30 flight days are
  `source_gap`. Sample reconcile of 2022-06-15 matched 24/24. Accepted and
  published (`copied: 752`, `checked: 0`). Report:
  `reports/batches/b53/report.md`.
- Batch b54: 0 state-vector rows, 0 GB, 0 flights.
  Validation outcome `passed` (0 complete hours, 744 `source_gap` hours,
  0 problems, 0 anomalies). Hourly global probes found no
  `state_vectors_data4` partition in May 2022. All 31 flight days are
  `source_gap`. Sample reconcile of 2022-05-15 matched 24/24. Accepted and
  published (`copied: 777`, `checked: 0`). Report:
  `reports/batches/b54/report.md`.
- Batch b55: 0 state-vector rows, 0 GB, 0 flights.
  Validation outcome `passed` (0 complete hours, 720 `source_gap` hours,
  0 problems, 0 anomalies). Hourly global probes found no
  `state_vectors_data4` partition in April 2022. All 30 flight days are
  `source_gap`. Sample reconcile of 2022-04-15 matched 24/24. Accepted and
  published (`copied: 752`, `checked: 0`). Report:
  `reports/batches/b55/report.md`.
- Batch b56: 0 state-vector rows, 0 GB, 0 flights.
  Validation outcome `passed` (0 complete hours, 744 `source_gap` hours,
  0 problems, 0 anomalies). Hourly global probes found no
  `state_vectors_data4` partition in March 2022. All 31 flight days are
  `source_gap`. Sample reconcile of 2022-03-15 matched 24/24. Accepted and
  published (`copied: 777`, `checked: 0`). Report:
  `reports/batches/b56/report.md`.
- Batch b57: 0 state-vector rows, 0 GB, 0 flights.
  Validation outcome `passed` (0 complete hours, 672 `source_gap` hours,
  0 problems, 0 anomalies). Hourly global probes on 2026-11-25 found no
  `state_vectors_data4` partition in February 2022. All 28 flight days are
  `source_gap`. Accepted and published (`copied: 702`, `checked: 0`). Report:
  `reports/batches/b57/report.md`.
- Batch b58: 0 state-vector rows, 0 GB, 0 flights.
  Validation outcome `passed` (0 complete hours, 744 `source_gap` hours,
  0 problems, 0 anomalies). Hourly global probes on 2026-11-25 found no
  `state_vectors_data4` partition in January 2022. All 31 flight days are
  `source_gap`. Accepted and published (`copied: 777`, `checked: 0`). Report:
  `reports/batches/b58/report.md`.
- Batch b59: 0 state-vector rows, 0 GB, 0 flights.
  Validation outcome `passed` (0 complete hours, 744 `source_gap` hours,
  0 problems, 0 anomalies). Hourly global probes found no
  `state_vectors_data4` partition in December 2021. All 31 flight days are
  `source_gap`. Accepted and published (`copied: 777`, `checked: 0`). Report:
  `reports/batches/b59/report.md`.
- Batch b60: 0 state-vector rows, 0 GB, 0 flights.
  Validation outcome `passed` (0 complete hours, 720 `source_gap` hours,
  0 problems, 0 anomalies). Hourly global probes found no
  `state_vectors_data4` partition in November 2021. All 30 flight days are
  `source_gap`. Accepted and published (`copied: 752`, `checked: 0`). Report:
  `reports/batches/b60/report.md`.
- Hour reconciliation matched 168/168:
  `reports/reconcile/20261114T221544Z-3852.json`.
- The fin small-box cross-check matched 168/168 (latitude 49.98–50.07,
  longitude 8.48–8.62): `reports/cross-check/20261114T223121Z-dde3.json`.
- Benchmark report: [docs/benchmark-report.md](docs/benchmark-report.md). The
  busiest day, 2026-07-15, is under every review threshold. Two years scales
  to about 55 GB and 19 hours of query time.
- `serials` stays out of v1. The 2026-07-15 comparison is in
  `reports/serials-ab/2026-07-15/`.
- Recovery: `2024-11-15T00` was interrupted after the Parquet file was
  published and before the manifest. Resume quarantined that file, committed
  the hour again with the same SHA256, and a repeat run left the day's
  manifests unchanged.

The CLI has `login`, `discover`, `collect-hour`, `run`, `collect-flights`,
`reconcile`, `cross-check`, `validate`, `report`, `accept`, `publish`,
`verify`, `export-manifests`, `catalog`, `summary` and `restore-check`.
`publish` copies an accepted batch to `$SLH_BACKUP_ROOT` and checks
SHA256. `export-manifests` and `catalog` need DuckDB
(`uv sync --locked --extra analysis`).

Next steps: none for collection — the dataset is signed off. Later,
optional:

1. Incremental collection for hours older than 48 h, if unattended OpenSky
   login is ever solved.
2. `rebuild-state` (recreate the SQLite index from manifests), a listed
   recovery helper that has not been needed.

Finished sign-off (2026-11-25): full `verify` passed with 0 problems over
35,086 files; restore tests from the external backup drive passed on b07, b47 and b48; dataset
summary, manifest export, contract and DuckDB catalog are on disk (M4, M5).
See the [dataset summary](docs/dataset-summary.md).

Standing orders: leave `serials` out. Do not upload Bronze. Do not recollect
b01–b60 unless a gate fails.

`OPENSKY_USERNAME`, `SLH_DATA_ROOT`, `SLH_BACKUP_ROOT` and `SLH_TOKEN_DIR`
must be set. If a run stops with `AUTH_REQUIRED`, run
`opensky-ingest login` and resume the same range. Do not print the username,
the token, or the login URL.

Silver for the pilot week (vertical slice V0 in the project plan) can start
in parallel. It is not the next acquisition step. ADR-001 to ADR-003 are
still Proposed. ADR-004 stays blocked on its spike.

## Documents

- [Design](docs/design.md): storage layout, dataset contract, commit protocol,
  validation, publishing and tool structure.
- [Batch plan](docs/batch-plan.md): pilot, all 60 monthly batches collected,
  five-year extension complete, gates and the session routine.
- [Dataset summary](docs/dataset-summary.md): the M5 sign-off record for both
  datasets, with per-month coverage and the lakehouse artifacts.
- [ADR-001](../docs/adr/ADR-001-local-execution-for-historical-acquisition.md):
  why acquisition runs locally.
- [ADR-002](../docs/adr/ADR-002-regional-dataset-and-monthly-batches.md): why a
  regional dataset in monthly batches.

## Dataset

| Item | Value |
|------|-------|
| Datasets | `eddf_r75km` v1 (state vectors) and `eddf_flights` v1 (flights) |
| Source | OpenSky Trino, `state_vectors_data4` and `flights_data4` |
| Region | About 150 km square around EDDF (49.36–50.71 N, 7.52–9.62 E) |
| Period | `[2021-11-01, 2026-11-01)` UTC, 43,824 hours. b01–b24 are collected; b25–b60 extend the start back to 2021-11 |
| Format | Parquet, ZSTD, explicit schema |
| Layout | State vectors `dt=YYYY-MM-DD/hour-HH.parquet`. Flights `dt=YYYY-MM-DD/flights.parquet` |
| `serials` column | Excluded from v1 after the 2026-07-15 A/B test |
| Local root | `$SLH_DATA_ROOT` (outside the repository) |
| Backup | `$SLH_BACKUP_ROOT` |
| Size | State vectors: 88.3 GB for the five years. Flights: 8.5 GB for 1,827 days |

Bronze keeps source columns with their original meaning and units. It does not
filter, clean, deduplicate or interpolate.

## Approach

1. **Discovery and benchmark.** Read-only schema and availability checks, a
   pilot week reconciled against the source and the legacy fin receipts, five
   benchmark days across seasons, a `serials` A/B test, and a deliberate
   interruption and resume test.
2. **Monthly batches.** Twenty-four batches, each with state-vector hours and
   flight days. The first four cover all seasons, then newest to oldest. The
   first twelve give twelve complete months.
3. **Per-batch record.** Hour manifests, a batch manifest, a report, ledger
   events and an acceptance record.
4. **Publish.** Verified backup to the second disk after acceptance. Bronze
   is not uploaded to the cloud.

## Scope

| Capability | Status |
|------------|--------|
| OpenSky Trino connection with OAuth login | Required |
| State vectors and flights datasets | Required |
| Discovery and benchmark report | Required |
| CLI and configuration files | Required |
| Hourly collection with retry and resume | Required |
| Parquet with explicit schema | Required |
| Hour and batch manifests with checksums | Required |
| Validation, reconciliation and batch reports | Required |
| pytest and GitHub Actions CI | Required |
| Local backup and verification | Required |
| DuckDB catalog and manifest export | Recommended (delivered, M4) |
| Docker | Optional |
| Cloud upload of Bronze, Cloud Run, Cloud Scheduler, Kubernetes | Out of scope |

## Acceptance

- A repeat run produces no duplicate files and no changed manifests.
- An interrupted run resumes from the last committed hour.
- Empty hours, failed hours and documented source gaps are kept distinct.
- Every committed file has a manifest with rows, size, checksum, SQL hash,
  schema version and source commit.
- Every batch has a report and an acceptance record before it is published.
- The dataset summary lists expected, complete, empty, gap-flagged and failed
  hours.
- A restore from the backup reproduces the manifest hashes.

## Risks

- **Interrupted collection.** The batch plan runs the most valuable months
  first and backs up each accepted batch.
- **Volume and load.** Row counts and scan size for the large region are
  estimates. The pilot decides.
- **Login expiry.** Sessions last a few days and need a manual login.
- **Source changes.** Two documented data gaps and one decoder change fall in
  the window.

## Outputs for later projects

An accepted Bronze dataset, manifests, a dataset contract, a dataset summary
and a DuckDB catalog (`metadata/datasets/catalog.duckdb`, views
`state_vectors`, `flights`, `hour_manifest`, `flight_manifest`,
`batch_manifest`, `known_gaps`, `processing_epochs`). Project 02 reads the
accepted hours through the manifests, on this machine.
