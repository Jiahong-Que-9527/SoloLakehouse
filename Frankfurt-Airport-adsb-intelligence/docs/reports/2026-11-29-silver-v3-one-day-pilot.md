# Silver v3: one-day BigQuery pilot for 2024-11-01

## Conclusion and scope

On 2026-11-29 a local Python controller submitted BigQuery jobs and completed a one-day Silver v3 pilot for `2024-11-01`. All seven core tables were built and all 26 SQL assertions passed. An independent Python comparison confirmed that the ordered tracks and airport candidate arrays of all 1,186 flight records are identical.

**This is a one-day acceptance. It is not an acceptance of a five-year backfill, a production rollout, or a migration of the old Gold layer or models.** What is kept is the regional state observations and flight tracks as the source provides them, with no promise of continuous or complete coverage of whole flights.

This record archives the facts of the pilot. Syncing this document to `main` does not mean the Silver v3 implementation branch is merged or released.

## 1. Authorization, environment and inputs

- The user explicitly approved a one-day pilot: process `2024-11-01` only, with a cumulative query scan cap of 20 GiB and new tables kept no longer than 48 hours.
- Cost rule: use only the free quota and eligible remaining welcome credit, with no out-of-pocket charges. Billing upgrades, capacity increases and a five-year backfill were not authorized.
- Compute job project: `slh-compute`. Data storage project: `slh-storage`. Location: `europe-west3`.
- The controller ran locally and the main computation ran in BigQuery. No existing VM was started, and no paid cloud runtime such as Colab or Vertex was created.
- Build identifier: `silver-v3-pilot-20261129a`.
- Bronze staging dataset: `slh-storage.aviation_bronze_v3_pilot_20261129a`.
- Silver result dataset: `slh-storage.aviation_silver_v3_pilot_20261129a`.
- State input: 24 hourly Parquet files, 2,579,805 rows, 53,491,038 bytes.
- Flight input: 1 Parquet file, 1,186 rows, 5,722,389 bytes.
- SHA256 of the input manifest set: `07f12eb9bc9905ebec4936c541010d0db5248f9261c5a217fe2ca42d8dde73c0`.

The raw GCS objects, old datasets, v2, Gold and model code were not modified.

## 2. Test process

### Phase A: offline contract and reference implementation first

The seven tables, deterministic identity keys and a small-data Python reference implementation were defined first, followed by the SQL, the run adapter and the Notebook. Tests cover duplicate records, stale positions, source gaps, missing coordinates, aircraft with flight records only, empty dates, invalid identities and times, and non-finite motion values.

SQLGlot/DuckDB differential checks compare the SQL with the Python reference results. A local pass is not treated as equivalent to a native GoogleSQL pass.

### Phase B: local controller and read-only preflight

Before execution, project permissions, billing linkage, GCS bucket location and readability, and the manifest, object path, size and generation of 25 source files were checked. The successful read-only preflight was at `2026-11-29T15:03:11Z`.

This phase created no dataset and submitted no load, query or dry run. The preflight checked object metadata and did not download the state Parquet files to recompute all SHA256 values.

One clarification on billing: having credit on an account does not mean an out-of-pocket charge can never occur. This pilot ran within the scope the user approved, after checking coverage against the official terms at the time. No Colab or Vertex eligibility for the credit was inferred from that.

### Phase C: load, build and failure recovery

After approval, two dedicated pilot datasets were created with a 48-hour default table TTL, and effective permissions on the new tables were checked.

State Parquet was loaded into BigQuery directly from GCS. Nested flight arrays were first normalized locally within bounds and then loaded, to preserve the difference between a NULL array, an empty array and NULL elements.

Loads and queries used deterministic job IDs, `WRITE_EMPTY` and conservative scan accounting. After a failure the existing job was recovered first, and completed results were never appended to or overwritten by switching IDs. Early failure evidence `-01` to `-04` is retained; the final `one-day-execution-05.json` succeeded.

### Phase D: independent acceptance and recovery proof

After the seven tables were built, all 26 assertions were run, and flight identities, duplicate weights, point counts and NULL flags were compared with an independent reference result from the local raw Parquet. The SHA256 of that local flight file matches the source manifest.

One further bounded query then compared, flight by flight, the typed canonical SHA256 of the full ordered track, the two airport candidate arrays and the array NULL flags, to check that nested content was not lost or reordered in the round trip.

Finally, the new-submission and dry-run methods were replaced with ones that fail immediately, and the original ten query steps were resumed. This proved that the recovery path submits no new job and adds no scan; the 26 load job receipts are identical before and after recovery.

## 3. Problems encountered and fixes

- **SDK configuration serialization:** `maximum_bytes_billed=None` is serialized by the real SDK as the string `"None"`, which makes the request invalid. Fixed by omitting unset fields for dry runs and requiring a valid scan cap on real queries.
- **JSON upload method signature:** an unsupported `retry=None` argument was used. Replaced with the supported `num_retries=0`, keeping the fixed job ID.
- **Float identity encoding difference:** BigQuery `FORMAT('%.17g', 0.1)` differs from Python and can change identity hashes. The v1 identity contract was not relaxed; a boundary-tested JS UDF reproduces the binary64 encoding and ties-to-even behaviour.
- **Native window key restriction:** BigQuery does not allow FLOAT64 as a `PARTITION BY` key of an analytic window. Replaced with the v1 canonical STRING, which keeps exact semantics.
- **Partition filtering and joins:** judging ranges by joining the manifest directly did not meet native partition pruning requirements. The 25 metadata rows are now read by date first and aggregated into a bounded array for segment gap checks. The mandatory partition filter was not turned off.
- **Native SQL syntax:** fixed a CTE named with the reserved word `nulls` and a WHERE clause without FROM.

The root cause is that the early mock and local-dialect tests did not cover the real SDK request format, method signatures and GoogleSQL engine constraints. Real SDK and SQL regression checks were added for the problems that surfaced. No source fidelity rule was relaxed to make a test pass.

## 4. Acceptance figures

Rows in the seven core tables:

- `observations`: 2,579,805.
- `segments`: 5,129.
- `segment_breaks`: 3,360.
- `flights`: 1,186.
- `daily_coverage`: 1,807.
- `source_partition_coverage`: 25.
- `daily_quality_summary`: 1, `status = passed`.

Fidelity and quality results:

- All 1,769 aircraft in the source states are retained.
- Exact duplicate records on the day: 0. Identity or time rejections: 0.
- Usable distinct position updates: 2,063,042. Not every state snapshot is treated as a distinct track point.
- Identity, duplicate weight, point count and NULL flags of all 1,186 flights match the independent reference result.
- Full hash comparison of 378,329 raw ordered track points and the two airport candidate arrays: 0 mismatched flights.
- All 26 SQL assertions have 0 violations. 12 native BigQuery identity vectors passed.
- The final offline suite passed 95/95, including 10,009 V8 float boundary and random cases and the SQL differential checks.

`daily_coverage` counts aircraft-date coverage, including aircraft with a flight record but no regional state observation, so its row count need not equal the number of aircraft in the state source.

## 5. Scan, cost and retention

- Billed scan for the build and 26 assertions: 4,365,221,888 bytes.
- Additional scan for full nested content verification: 16,777,216 bytes.
- Total: **4,381,999,104 bytes, or 4.0810546875 GiB**, below the approved 20 GiB.
- Queries priced at list price come to about **€0.02908**, before free quota and credit. This is not the actual bill, nor a complete total including storage and transfer.
- Logical storage including staging is 2,820,975,301 bytes. Physical storage byte metadata was not obtained.
- The default table TTL of both datasets is `172800000` ms. Expiry metadata was verified on every materialized pilot table.
- Core tables are expected to expire at **2026-12-01 15:29:56–15:29:59 UTC**.
- A read-only expiry check is scheduled for `2026-12-01 17:00 UTC`, automation ID `aut_227f02df60010Ipd9jFs53Kulj`. It may only list, get and record evidence; it may not delete tables or submit queries.

As of this record, **the actual billed charge and the final table removal have not been verified**. A configured TTL does not mean deletion has happened, and retention is not extended automatically.

## 6. Rechecking in BigQuery

Keep `slh-compute` as the query project and use location `europe-west3`. The following is an example and does not mean the query was rerun when this document was archived:

```sql
SELECT
  day_utc,
  status,
  source_state_rows,
  retained_distinct_states,
  usable_position_updates,
  segments,
  segment_breaks,
  retained_flight_records
FROM `slh-storage.aviation_silver_v3_pilot_20261129a.daily_quality_summary`
WHERE day_utc = DATE '2024-11-01';
```

Core table reads must filter on `day_utc`; `source_partition_coverage` uses `partition_date_utc`. Check the estimated scan and set Maximum bytes billed, for example `2147483648` bytes per query; `LIMIT` does not guarantee a smaller scan. After the tables expire this query is no longer available, and the evidence files are the record of historical acceptance.

## 7. Code and evidence locations

The implementation path from the project root is `Frankfurt-Airport-adsb-intelligence/02-aviation-transformation/silver_v3_cloud/`. This acceptance corresponds to implementation branch `feat/silver-v3-local`, commit `04c99d8`. At the time of archiving that implementation had not been pushed or merged, so do not assume the implementation files below exist on GitHub `main`.

- Machine-readable acceptance summary: `evidence/2026-11-29-one-day-acceptance.json` in the implementation directory, verification time `2026-11-29T15:53:32Z`.
- Development and debugging ledger: `LOCAL_PROGRESS.md`. Seven-table field contract: `src/silver_v3_cloud/contracts.py`.
- Latest standalone Notebook: `notebooks/silver_v3_one_day_local_bq.ipynb`. Generated, syntax-checked and saved without output; **not executed cell by cell**. The actual entry point is the local `pilot_cli` sharing the same code. The first two Notebooks are kept as historical versions.
- Implementation commit sequence: `cc1862b` → `c540033` → `438de55` → `b384639` → `04c99d8`.
- The detailed evidence directory is on the operator's machine, not in this repository. It contains `one-day-execution-05.json`, `post-run-verification.json`, `fixed-id-resume-verification.json`, `nested-flight-payload-parity.json`, and the authorization, credit basis and failed-run records. This document copies no credentials, access tokens or raw data.

## 8. Not yet done

This pilot did not verify other dates or large-scale runs, compatibility with the old Gold layer or models, optional geometry enrichment, or cell-by-cell Notebook execution. Overall availability of historical observations is still unknown, and no five-year backfill has been started or approved. Reconciliation against the actual bill, physical storage metrics and confirmation of expiry removal remain to be checked.
