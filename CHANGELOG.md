# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [v2.6.2] - 2026-12-09

Security and operability patch for the archived lakehouse platform
(`release/2.6`, built from the pinned snapshot `741e6da`). It supersedes v2.6.1.

### Security
- v2.6.1 shipped publicly known default credentials (MinIO `sololakehouse123`,
  PostgreSQL `postgres`, OpenMetadata MySQL root `password`, `openmetadata_password`,
  `airflow_pass`, Airflow/Superset `admin`, the upstream quickstart Fernet key) and
  published every port on all interfaces. **Treat those values as leaked** and rotate
  them on any instance that ran v2.6.1.
- om-mysql no longer runs the vendor init script that created
  `openmetadata_user`/`airflow_user` with fixed passwords. A one-shot `om-db-users`
  service creates or rotates both accounts from `OPENMETADATA_DB_PASSWORD` and
  `AIRFLOW_DB_PASSWORD` on every start; the `airflow_pass` / `openmetadata_password`
  fallbacks are removed.
- The bundled Airflow admin (OpenMetadata ingestion) takes
  `OPENMETADATA_AIRFLOW_ADMIN_PASSWORD` instead of the image default `admin`.
- `SUPERSET_SECRET_KEY`, MinIO and PostgreSQL credentials are required (`${VAR:?}`);
  templates carry empty values only, and code no longer falls back to `sololakehouse123`.
- `make init-env` generates random values for every empty secret; `make setup` and
  `make up*` run `make check-secrets` and refuse empty or publicly known defaults.

### Operability (from the pinned snapshot, verified)
- MinIO, Inc. no longer publishes `minio/minio` / `minio/mc` images (pulls fail on
  Docker Hub and quay.io), so a fresh `make setup` could not start. The stack now uses
  the Pigsty community rebuild (`pgsty/minio`, `pgsty/mc`), pinned by digest; the
  unpinned `minio/mc:latest` is gone.
- Every long-running service has `restart: unless-stopped`; one-shot jobs say `"no"`.
- Every published port binds `127.0.0.1`; om-mysql and Elasticsearch are not published.

### Guardrails
- New `Guardrails` workflow: incremental gitleaks scan of new commits, and
  `scripts/compose-lint.py` (restart policy, loopback ports, no secret fallbacks).

### Docs and licence
- README states this is the archived platform, links back to `main`, and warns
  against public exposure. Broken CI badge and the MIT badge are replaced; the
  LICENSE file now matches the repository's Apache-2.0 licence (earlier releases
  remain available under the terms they were published with).

### V3 repository design — 2026-11-10

- Add complete single-repository construction/migration/recovery design and responsibility READMEs; no hardware, IaC/chart/Flux deployment is implemented.
- Rewrite README and current reading routes; preserve original signed text and all prior unchecked-task provenance in a hash-indexed archive.
- Disable generic data-destruction Make targets; add non-runtime help/docs integrity checks and behavior regression tests.
- Retain existing Python, dataset, Docker/Compose and operated-workload boundaries; hardware/runtime acceptance remains unexecuted.

### Added
- **D5 / L5–L7 finance-domain deepening:** freshness SLA (`update_pattern`,
  `max_staleness_days`, WARN Dagster asset checks); ECB EXR FX panel
  (`fin.ecb_fx_rates_*`); daily Gold `fin.eur_market_daily_gold` with EWG in EUR;
  optional `make superset-eur-tile`.

### Changed
- **D6 platform positioning (2026-11-04):** make the personally operated data/AI platform visible in README and project/workload guides; aviation is the main operated domain and finance the public reference. Distinguish separate aviation implementation, dated operator-reported evidence, and planned Proxmox infrastructure. Align architecture, roadmap/backlog, and agent summaries without a runtime or release change.
- **Repo slim (ops transition):** archive superseded assessment / state /
  v2.6 plan docs under `docs/history/` with SUPERSEDED banners; drop unused
  pre-v2.9 architecture image binaries; point demo runbook bindings at
  `docs/DEMO_RUNBOOK_EN.md`; scrub stale “CSV implementation lag” prose now
  that L4 Phase 1 removed the sample path.
- **`K18`:** remove unused Dagster `ParquetIOManager` and `MinioResource`
  registrations (`dagster/io_managers.py` deleted).
- **`L4` execution phases (2026-09-04):** Phase 1 (active) — batch sources 1
  (ECB DFR/MLF) + 2 (EWG live) through full medallion path; Phase 2 (deferred)
  — streaming crypto (PR2/PR3). Documented in `TASKS.md`, `docs/roadmap.md` D4,
  `AGENTS.md`.
- Agent contract (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules/sololakehouse.mdc`,
  routing map): **DAX sample CSV is retired by D4** — not an option on demo,
  production, CI design, or future planning. Policy P0 and outcome D (split demo
  with sample DAX) are revoked. Updated `layer1-source-selection-criteria.md`,
  `layer1-source-survey.md`, `DEMO.md`, `architecture.md`, and ADR-004 amendment.
- Owner Decision `2026-09-03` (`L3`, `docs/roadmap.md` `D4`): overrides
  `L2`'s recommendation to keep the DAX sample CSV under a demo-only policy
  — no leg may stay on a static file, in demo or production. ECB remediates
  in place (extends to DFR/MLF); DAX is retired and replaced by a live
  proxy, EWG (iShares MSCI Germany ETF) via Alpha Vantage, with new dataset
  IDs at all three medallion layers (`fin.german_equity_proxy_daily_bronze`
  / `_silver` / `fin.ecb_german_equity_proxy_features_gold`) and the old
  DAX-named contracts deprecated in place, not deleted. A new streaming
  crypto leg (`fin.crypto_trades_bronze`, Kraken/Binance public WebSocket →
  single-node Redpanda → a genuinely isolated `dagster_crypto` Dagster code
  location, its own image/workspace file, zero crypto-specific code added
  to any Core file) carries the streaming half of the platform's governance
  story, with `retention: 30_days_streaming_governance_probe` and
  `delivery_semantics: at_least_once` stated explicitly. This lifts two of
  Block `L`'s non-goals (streaming ingestion, a new optional platform
  service), scoped only to the crypto leg — the D2 entity split and v3.0
  remain non-goals. Full task list: `TASKS.md` Block `L`, `L4` (Phase 1 batch
  pipeline first; Phase 2 streaming/crypto deferred).
- Owner Decision `2026-08-15`: independent external sign-off is not a blocking
  gate. Protocol files under `docs/external-validation/` are retained as
  historical traces. The active backlog is Block `L` (Layer 1 source research
  and remediation) in `TASKS.md`. The layer diagram is recorded in
  `docs/architecture.md` and `TASKS.md`.

### Fixed
- Dagster GraphQL adapter no longer references the removed
  `EventTextMetadataEntry` type (Dagster 1.12), which blocked automatic and
  manual lineage evidence collection.
- `lineage_evidence_sensor` defaults to `RUNNING`, yields an explicit skip reason
  after emission, and monitors all code locations so workspace-launched runs
  trigger evidence emission.
- `make pipeline` / `make demo` now launch jobs through the Dagster workspace
  (with `scripts/wait-for-dagster-run.py`) so runs carry a repository origin.
- `scripts/init-minio.sh` no longer depends on `grep` inside the MinIO `mc`
  image and recognizes the actual Object Lock JSON shape from `mc stat --json`.

### Added
- Dagster `lineage_evidence_sensor` emits lineage evidence automatically when a
  governed asset materializes in a successful run, replacing the manual CLI with
  a hand-copied Dagster run ID for the default pipeline path.
- MinIO Object Lock on the audit bucket (`GOVERNANCE`, default retention
  `2555d`), verified by `make verify` through the MinIO API.
- Causal snapshot↔run binding: governed Dagster materializations stamp
  `iceberg_snapshot_id` metadata, and `LineageEvidenceJoiner` rejects a mismatch
  with the current Iceberg snapshot.
- CI and `make test-cov` now include `governance/` and `dagster/` in the
  coverage gate.
- Unit tests for `dagster/assets.py` and automatic lineage-evidence emission.

### Deferred external-validation gate
- External validation of Block J is deferred to the integrated post-v2.9
  candidate; it does not pause v2.8, v2.7, or v2.9 development.

## [v2.6.1] - 2026-07-31

### Fixed
- `RUNTIME_VERSION` now matches the released version (`slh-v2.6.1`). In
  `v2.6.0` it defaulted to `slh-v2.5.1`, and because `runtime_version` is a
  required field of every `LineageRecord`, all governance evidence produced by
  that release recorded the wrong runtime version. The release drill was re-run
  and the manifest read back to confirm the corrected value; see
  `docs/v2.6-release-readiness.md`.

### Changed
- The published repository is **English-only**. Chinese working documents are
  maintained locally under `docs/local-cn/` and excluded from publication.
- `docs/roadmap.md` and `TASKS.md` are the sole authorities for version scope
  and execution order. Conflicting 2026-05-05 planning notes are superseded and
  no longer published.
- Planning now uses measured delivery velocity rather than optimistic estimates,
  and publishes version **order** rather than dates.
- Recorded decisions D1 (v2.7/v2.8 ordering, provisionally v2.8 first pending
  external input), D2 (entity split deferred indefinitely), and D3
  (portal/Keycloak is sandbox-only).
- Release readiness now requires **external validation**: at least one person
  outside the project runs `make setup` and the version's core command on their
  own machine.

### Added
- `AGENTS.md` is now the shared, tool-neutral contract for every agent working
  in this repository: authority chain, current version state, decision gates,
  hard rules, validation commands, and repository map.
- `.cursor/rules/sololakehouse.mdc` — Cursor previously had no project entry
  point and began every session without the roadmap or baseline constraints.
- `scripts/check-agent-docs.py` and `make check-agent-docs`, wired into CI:
  fails the build when an agent entry point goes missing, stops pointing at the
  contract, or starts duplicating version state.
- v2.6.1 scope defined in `TASKS.md` as Blocks `R` and `J`.

## [v2.6.0] - 2026-07-31

### Added
- v2.6 dataset contracts, governed quality checks, three-source lineage
  evidence adapters, canonical SHA-256 manifests, and audit-bucket output via
  `make lineage-evidence`.
- v2.6 release readiness gate requiring one complete OpenMetadata, Iceberg, and
  Dagster evidence drill for the governed Gold dataset.

### Known limitations
- The v2.6 evidence command requires a pre-ingested OpenMetadata Trino table,
  a local-only read token, a successful Dagster materialization, and a current
  Iceberg snapshot. It intentionally emits no partial artifact when any source
  is unavailable.
- Audit output is a stable object layout and canonical manifest, not an Object
  Lock/WORM retention implementation, automated catalog ingestion, production
  RBAC, or a regulatory-compliance claim.
- Evidence generation is **operator-triggered**, not automatic: it requires a
  Dagster run ID supplied by hand. Automatic emission is deferred to v2.6.1.
- One governed dataset (`fin.ecb_dax_features_gold`) has a recorded drill; the
  other four contracts exist but have not produced evidence. Deferred to v2.6.1.
- The three-source join verifies that names are consistent across sources, but
  does **not** verify that the Iceberg snapshot was produced by the referenced
  Dagster run. Causal binding is deferred to v2.6.1.

### Changed
- Standardized runtime to a single v2.5 execution path (`make pipeline` via Dagster only).
- Promoted OpenMetadata and Superset from optional profiles to default mandatory stack components.
- Updated verification/bootstrap/release docs to reflect v2.5 single-track operations.
- Local Compose durable state uses **bind mounts** under `docker/data/` (with `make prepare-data-dirs`) instead of Docker named volumes; `make clean` removes those directories and purges legacy named volumes when present.

### Known defect (fixed in v2.6.1)
- `RUNTIME_VERSION` defaults to `slh-v2.5.1` in this release, so every evidence
  manifest produced by `v2.6.0` records the wrong runtime version. Because
  `runtime_version` is a required field of `LineageRecord`, evidence generated
  from this tag misattributes itself to the previous runtime. Upgrade to
  `v2.6.1`, or set `RUNTIME_VERSION` explicitly in the environment.

### Fixed
- `scripts/bootstrap-postgres.py` verifies TCP PostgreSQL credentials after Docker-exec bootstrap and aligns the DB role password with `.env` when it has drifted from the data directory (avoids recurring Hive Metastore auth failures).

### Removed
- Legacy host-side pipeline entrypoint (`scripts/run-pipeline.py`).
- Legacy Makefile switches and targets (`PIPELINE_MODE`, `pipeline-v1`, `pipeline-legacy`).

## [v2.5.0] - 2026-03-28 (reference extension)

**Note (2026-04):** Subsequent mainline changes merged OpenMetadata and Superset into the default `make up` path (Compose is always stacked from the `Makefile`; profile-only `make up-openmetadata` / `make up-superset` targets were removed). Local persistence later moved from Docker named volumes to `docker/data/` bind mounts.

### Added
- Apache Iceberg Gold table via Trino (`iceberg.gold.ecb_dax_features_iceberg`) with Hive Metastore as the catalog backend (see [ADR-013](docs/decisions/ADR-013-iceberg-gold-trino.md)).
- Trino `iceberg` catalog configuration template (`config/trino/catalog/iceberg.properties`).
- Optional OpenMetadata 1.5.x compose profile (`make up-openmetadata`) for data catalog, metadata lineage, and Trino connector discovery (see [ADR-014](docs/decisions/ADR-014-openmetadata-optional-profile.md)).
- Optional Apache Superset 6.0.0 compose profile (`make up-superset`) with Trino SQLAlchemy support for SQL and dashboard exploration.
- Automatic Superset bootstrap for two Trino connections: `trino_iceberg_gold` and `trino_hive_default`.
- Integration test for Trino Iceberg table creation and query (`tests/integration/test_trino_iceberg.py`).
- `make verify-openmetadata` target for optional service health-check.
- `make verify-superset` target for optional Superset health-check.

## [v2.0.0] - 2026-03-28

### Added
- Dagster orchestration layer: six software-defined assets (`ecb_bronze`, `dax_bronze`, `ecb_silver`, `dax_silver`, `gold_features`, `ml_experiment`).
- `full_pipeline_job` Dagster job replacing the linear legacy script as the default execution path.
- `daily_pipeline_schedule` (weekdays 06:00 UTC) and `ecb_data_freshness_sensor` (30-minute interval).
- `gold_features_min_rows_check` asset check as a quality gate.
- Dagster webserver and daemon services in Docker Compose; `dagster_storage` PostgreSQL database.
- `dagster/io_managers.py` with `ParquetIOManager` for DataFrame-native asset experiments.
- `make pipeline` defaults to v2 Dagster path (legacy `PIPELINE_MODE` / script path removed in v2.5+).
- Bootstrap script (`scripts/bootstrap-postgres.py`) with Docker-exec and TCP fallback modes.

### Changed
- `make pipeline` now invokes Dagster job by default (was legacy script in v1).
- Harden integration test execution and local release bootstrap.

## [v1.0.0] - 2026-03-26

### Added
- Complete SoloLakehouse core stack with Docker Compose services:
  MinIO, PostgreSQL, Hive Metastore, Trino, and MLflow.
- Ingestion layer with schema validation, bronze quality checks, collectors, and rejected-record handling.
- Transformation layer for Bronze-to-Silver and Silver-to-Gold feature engineering.
- ML training and MLflow experiment evaluation modules.
- End-to-end pipeline and environment verification scripts.
- Unit and integration test scaffolding plus CI workflow for lint, typecheck, and tests.

### Changed
- Upgraded all dependencies to latest stable versions: MinIO RELEASE.2025-09-07,
  PostgreSQL 17, Trino 480, MLflow 3.10.1, PyArrow 23.0.1, Pydantic 2.12.5,
  XGBoost 3.2.0, scikit-learn 1.8.0, structlog 25.5.0, ruff 0.15.7, mypy 1.19.1.
- Standardized project quality tooling with Ruff and MyPy configuration files.
- Expanded repository documentation for deployment, quick validation, and troubleshooting.

### Fixed
- Improved pipeline reliability with retry handling for ingestion steps.
- Added explicit health and readiness checks to reduce startup ambiguity across services.
