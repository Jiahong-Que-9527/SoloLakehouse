# Google Cloud project roadmap

Deliver, govern and operate small data products on Google Cloud, using German electricity load data and synthetic airport events.

**Status:** all six projects verified on Google Cloud, Nov 2026, in one test project with small, bounded datasets. This is a record of past runs, not a live service.

**Delivered**

- **G01 · European Energy Pipeline** — a Cloud Run Job published versioned windows to Cloud Storage and BigQuery in manual runs and a manually triggered Cloud Scheduler run. The weekly schedule was configured, and its first automatic run has no recorded result. [Cloud verification](01-european-energy-pipeline/docs/cloud-verification.md) · [Local annual acceptance](01-european-energy-pipeline/docs/year-2025-verification.md)
- **G02 · Energy Analytics API** — authenticated FastAPI on Cloud Run over an authorized BigQuery view: caller/runtime identity split, query guards, revision rollback, bounded load check. [Cloud verification](02-energy-analytics-api/docs/cloud-verification.md)
- **G03 · Aviation Event Processing** — seeded airport and energy fixtures fold through a Pub/Sub pull consumer and one transactional BigQuery script into one current state per entity: dedup, revision ordering, conflicts, quarantine, retry recovery, crash-safe redelivery and dead-letter replay verified live. [Cloud verification](03-aviation-event-processing/docs/cloud-verification.md)
- **G04 · Governed Energy Data Product** — a contract gate, restricted views and an append-only release ledger; blocked, withdrawn and republished releases were exercised live. [Cloud verification](04-governed-energy-data-product/docs/cloud-verification.md)
- **G05 · Energy Forecasting MLOps** — training and the model registry ran locally on a pinned fixture; batch scores went to BigQuery, with a rollback drill. [Step records](05-energy-forecasting-mlops/docs/implementation.md)
- **G06 · Cloud Platform Factory** — two isolated environments from one Terraform template, deployed from GitHub Actions, checked for isolation and then destroyed. [Acceptance record](06-cloud-platform-factory/evidence/g06-acceptance.md)

**Run the tests** (Python 3.12+ and uv; no cloud account)

```bash
cd gcp/01-european-energy-pipeline   # 01 to 05 use the same commands
uv sync --locked && uv run --locked pytest
```

## Evidence

| Project | Record |
|---|---|
| G01 | [Cloud verification](01-european-energy-pipeline/docs/cloud-verification.md) · [local annual acceptance](01-european-energy-pipeline/docs/year-2025-verification.md) |
| G02 | [Cloud verification](02-energy-analytics-api/docs/cloud-verification.md) |
| G03 | [Cloud verification](03-aviation-event-processing/docs/cloud-verification.md) |
| G04 | [Cloud verification](04-governed-energy-data-product/docs/cloud-verification.md) |
| G05 | [Step records](05-energy-forecasting-mlops/docs/implementation.md) |
| G06 | [Acceptance record](06-cloud-platform-factory/evidence/g06-acceptance.md) |

Not recorded: the first run fired by the weekly G01 schedule. The recorded scheduler run was started by hand.

## Projects in learning order

1. **G01** · [European Energy Pipeline](01-european-energy-pipeline/README.md)
   Deploy a scheduled batch job and publish a repeatable electricity-load table.
   Status: **cloud delivery accepted 2026-11-20** — [verification](01-european-energy-pipeline/docs/cloud-verification.md)
   [Design](01-european-energy-pipeline/docs/design.md) · [Implementation plan](01-european-energy-pipeline/docs/implementation.md)
2. **G02** · [Energy Analytics API](02-energy-analytics-api/README.md)
   Serve approved indicators through an authenticated, measured REST API.
   Status: **cloud delivery accepted 2026-11-20** — [verification](02-energy-analytics-api/docs/cloud-verification.md)
   [Design](02-energy-analytics-api/docs/design.md) · [Implementation plan](02-energy-analytics-api/docs/implementation.md)
3. **G03** · [Aviation Event Processing](03-aviation-event-processing/README.md)
   Test duplicate and late events, retries, dead-letter handling and replay.
   Status: **cloud delivery accepted 2026-11-21** — [verification](03-aviation-event-processing/docs/cloud-verification.md)
   [Design](03-aviation-event-processing/docs/design.md) · [Implementation plan](03-aviation-event-processing/docs/implementation.md)
4. **G04** · [Governed Energy Data Product](04-governed-energy-data-product/README.md)
   Release a quality-checked data product with access and provenance evidence.
   Status: **first governed release recorded 2026-11-21** — gate passed on real G01 output, the view serves the analyst only, and the release/withdrawal drill ran live; evidence plus the five defects fixed on the way in [cloud verification](04-governed-energy-data-product/docs/cloud-verification.md)
   [Design](04-governed-energy-data-product/docs/design.md) · [Implementation plan](04-governed-energy-data-product/docs/implementation.md)
5. **G05** · [Energy Forecasting MLOps](05-energy-forecasting-mlops/README.md)
   Train, register, batch-score and roll back a versioned model.
   Status: **complete 2026-11-23** — local training and registry, batch scoring into BigQuery and a rollback drill; see the [step records](05-energy-forecasting-mlops/docs/implementation.md)
   [Design](05-energy-forecasting-mlops/docs/design.md) · [Implementation plan](05-energy-forecasting-mlops/docs/implementation.md)
6. **G06** · [Cloud Platform Factory](06-cloud-platform-factory/README.md)
   Provision isolated environments and demonstrate repeatable deployment, cost tracking and retirement.
   Status: **complete 2026-11-23** — two isolated stacks applied, verified and destroyed; see the [acceptance record](06-cloud-platform-factory/evidence/g06-acceptance.md)
   [Design](06-cloud-platform-factory/docs/design.md) · [Implementation plan](06-cloud-platform-factory/docs/implementation.md)

## Project handoffs and independent delivery

- **Data product and forecasting (G01 → G04 → G05).** G01's cloud publication writes a source release ID and ingestion timestamp; local Parquet and manifests remain the local path. G04 validates that input, preserves its identity in a separately versioned product release, and exposes the approved data. G05 trains on a pinned fixture and derives average MW from interval energy in MWh and interval duration.
- **API access (G02).** G02 delivered against its own seeded read-only view and test identities. In an integrated deployment, callers need permission to invoke the API and its runtime identity needs permission to query G04's approved view; this integrated path was not exercised.
- **Event processing (G03).** Seeded energy revisions and synthetic airport events exercise duplicate delivery, retries and replay against independently expected results. G03 owns its output table and can run alongside the batch projects.
- **Environment provisioning (G06).** The factory reuses verified deployment patterns and exercised its batch template with a one-row reference workload. Its [acceptance evidence](06-cloud-platform-factory/evidence/g06-acceptance.md) covers two isolated environments, scoped identities and retirement.

The separate [aviation serving integration](../Frankfurt-Airport-adsb-intelligence/06-model-serving/README.md)
can apply G05 delivery practices to the flagship model.

## Cost gate

**Cost gate (all agents):** Use only the free tier and verified, eligible,
remaining Free Trial credits. Follow the
[mandatory GCP cost gate](../AGENTS.md) for spending limits, verification
and owner approvals.

## What's next

All six projects are complete. The notes below are the operating log from November 2026.

**Operational checks recorded 2026-11-22**

- The G01 scheduler (`energy-weekly`) was due to fire for the first time on Monday **2026-11-23, 05:15 Europe/Berlin**. The result was not recorded here. Baseline recorded 2026-11-22 (read-only): four executions, four `energy.load_release` rows — all `passed`, all with `git_sha` null — the latest `0f249cdb2d1c44ab8155fb810b178302` published 2026-11-20T20:18:44Z by the forced run. The expected result was a fifth row, a scheduled-run execution id from the `energy-job` identity, and the first manifest with a real `git_sha` (`7322e658…`). The full checklist lives in the [G01 cloud verification](01-european-energy-pipeline/docs/cloud-verification.md).
- **G02 traffic policy re-pin applied 2026-11-22**: the rescued Cloud Run traffic block ([PR #250](https://github.com/Jiahong-Que-9527/SoloLakehouse/pull/250)) went through the CI apply with a `gcp-test` gate approval; on 2026-11-22, Cloud Run was configured to route 100% of traffic to its latest revision (`energy-api-00004-bwx`).
- **Cost housekeeping recorded 2026-11-22** (read-only inventory plus a scoped cleanup): Artifact Registry went from 78 to 12 image versions — each package keeps only the live push group, resolved from the running deployments (`energy-pipeline:2ef73750`, `aviation-event-consumer:6147640a`, `energy-product-publisher:703b62a2`, and the energy-api digest pin `sha256:0bebbb7a…`). The live digest was pull-verified after deletion, so scale-to-zero cold starts keep working; released layers return to the 0.5 GB free tier as async GC completes (month cost ~$0). The `billing_export` BigQuery dataset is created and waits on the console-side "Standard usage cost" toggle (not configurable via gcloud v594); spend alerts are already covered by the existing €100 and €50 monthly budgets with 50/90/100% thresholds.
- Keep the standing [cost gate](../AGENTS.md) in force for every plan and apply: expected SKUs only, 0 destroys, owner approval for anything unexpected.

**G05 — Energy Forecasting MLOps: complete (2026-11-23, five steps recorded Nov 22–23).** Step 1 (2026-11-22, [PR #253](https://github.com/Jiahong-Que-9527/SoloLakehouse/pull/253)): a deterministic pinned fixture — now `g05-fixture-v2` after the step-3 re-pin — the average-MW target conversion and dataset validation with release refusals. Step 2: frozen chronological train/validation/holdout windows with the issue-time cutoff rule, and a leakage validator that re-derives the contract from every feature row — a supplied future feature is refused. Step 3: the seasonal-naive baseline vs a fixed-seed LightGBM candidate on the frozen holdout — candidate **0.212 MW** vs **4.897 MW** (the v1 waveform's only noise was unlearnable by any feature set, which made the baseline unbeatable). Step 4: the MLflow registry with the promotion gate — baseline = version 1, candidate = version 2, manifest and evaluation report committed, and a deliberately losing candidate refused with its experiment run recorded. Step 5: batch scoring into `energy_ml.prediction` (`europe-west3`, outside Terraform, recorded as-built) with a MERGE upsert keyed on (model_version, interval_start); the rollback drill re-scored the same holdout day with version 1 and the serving record holds both versions side by side; one BigQuery row traced back to its model version, release id and feature build. G05 trained on the pinned synthetic fixture. G04's separately verified [publication drill](04-governed-energy-data-product/docs/cloud-verification.md) blocked, withdrew and republished a governed release.

G04 residue, to fold into a hardening pass:

1. ~~Record `git_sha` in the publish manifest~~ — resolved 2026-11-22: the deploy workflow passes `git_sha=${GITHUB_SHA}` into the job's `GIT_SHA` env, so scheduled and on-demand runs stamp the built commit into the manifest and the `load_release` ledger.
2. Catalog and native lineage evidence stays unavailable in the test project; manifest lineage (release → input release → checksum → image tag) is the recorded substitute.

**After G05**

- **G06 — Cloud Platform Factory: complete (2026-11-23).** Turned the proven delivery patterns (WIF pipeline, bootstrap record, teardown) into a reusable template with two isolated environments and retirement evidence. [Acceptance record](06-cloud-platform-factory/evidence/g06-acceptance.md)

## Delivery playbook (settled by G01 + G02)

The repeatable path every G-project follows, written down so nothing is relearned:

1. **Bootstrap before the first merge.** Create out-of-Terraform prerequisites with `gcloud` — artifact registry, deployer IAM grants — and `terraform import` them into the project's state prefix (`gcp/<nn>-<name>`). Record the as-built in the project's `infra/BOOTSTRAP.md`. G02 did this proactively; G01's post-merge build-push incident is the reason the rule exists.
2. **Plan against the real state locally** before opening the PR: expected adds only, **0 destroys**, only SKUs the Free Trial covers. Anything unexpected stops for the owner's decision ([cost gate](../AGENTS.md)).
3. **Ship through CI.** A PR runs the project's tests. Only the `energy-cloud`, `energy-api`, `aviation-event-cloud` and `governed-energy-product-cloud` workflows also build an image without pushing it; G05 has tests only. Offline Terraform checks run when their paths change. Jobs that sign in to Google Cloud are skipped unless the repository variable `GCP_DELIVERY_ENABLED` is `true`; it is unset by default. When it is on, PR plan jobs run. The `gcp-test` approval applies only to apply/deploy jobs that declare that environment; the G06 `dispatch` job does not. Everything pins `europe-west3`.
4. **Close with evidence.** A `docs/cloud-verification.md` records what was proven — identity denials, window semantics, rollback, bounded load, bytes billed — and the README status moves to accepted. Helper scripts stay outside the repo; their results, not the scripts, are the deliverable.
