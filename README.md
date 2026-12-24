# SoloLakehouse

<p align="center">
  <picture>
    <source media="(max-width: 800px) and (prefers-color-scheme: dark)" srcset="docs/images/readme-hero-mobile-dark.svg">
    <source media="(max-width: 800px)" srcset="docs/images/readme-hero-mobile.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme-hero-dark.svg">
    <img src="docs/images/readme-hero-light.svg" alt="SoloLakehouse, a reference data and AI platform, built and verified: ingest, validate and model, serve, operate" width="100%">
  </picture>
</p>

SoloLakehouse is a reference data and AI platform I built and verified: six independent projects, from raw ingestion to monitored delivery. Each has its own code, tests and recorded evidence.

It is my personal engineering portfolio, written for recruiters and hiring engineers. Three ways in:

- **Two minutes:** read the [three highlights](#three-highlights).
- **Going deeper:** pick one of the [six projects](#the-six-projects) and follow its evidence link.
- **Hands on:** [run the tests locally](#run-locally). No cloud account is needed.

## The six projects

- **[Frankfurt Airport ADS-B Intelligence](Frankfurt-Airport-adsb-intelligence/README.md)**: can incomplete aircraft position data support repeatable analysis?
  A resumable collector with checksums, DuckDB data layers, a release gate, and a taxi-in time model served from a local container.
  *Status: complete locally; data releases verified on Google Cloud, Nov 2026. The model was not deployed to the cloud.* [Evidence](Frankfurt-Airport-adsb-intelligence/docs/project-plan.md)

- **[Google Cloud](gcp/README.md)**: how are data products delivered and controlled on managed services?
  A Cloud Run batch job, an authenticated API, event processing with replay, governed releases, forecasting, and disposable environments built with Terraform.
  *Status: verified on Google Cloud, Nov 2026. One test project with small, bounded datasets. This is a record of past runs, not a live service.* [Evidence](gcp/README.md#evidence)

- **[Data Engineering](Data-engineering/README.md)**: can messy electric-vehicle charging data become a tested warehouse?
  Resumable ingestion, dbt models with tests and contracts, history tracking, Airflow recovery, and cost limits on BigQuery.
  *Status: complete locally; warehouse verified on Google Cloud, Nov 2026. Station, price and currency data are public; charging sessions are synthetic.* [Evidence](Data-engineering/README.md#stage-status-and-evidence)

- **[ML Engineering](Mlops-engineering/README.md)**: can one model go from features to monitored retraining without leaking future data?
  Time-correct features, backtests, a model registry with a release gate, batch and API serving, drift alerts, and Dagster jobs.
  *Status: complete locally. All data is synthetic.* [Evidence](Mlops-engineering/README.md#evidence)

- **[DevOps Engineering](Devops-engineering/README.md)**: how does a code change reach a verified deployment and recover from a bad one?
  Container builds with security scans, deployment by image digest, GitOps on Kubernetes, incident drills, and a template reused for a second service.
  *Status: complete locally, on a single-node k3d cluster with synthetic data.* [Evidence](Devops-engineering/README.md#evidence)

- **[Databricks](databricks/README.md)**: how does a small governed lakehouse work on Databricks?
  Delta tables, scheduled jobs, change data capture, Unity Catalog lineage, and forecasting with model rollback.
  *Status: verified on Databricks Free Edition, Nov 2026. One workspace identity, so access separation between teams was not tested.* [Evidence](databricks/README.md#evidence)

## Where each project ran

<p align="center">
  <picture>
    <source media="(max-width: 800px) and (prefers-color-scheme: dark)" srcset="docs/images/architecture-mobile-dark.svg">
    <source media="(max-width: 800px)" srcset="docs/images/architecture-mobile.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/architecture-dark.svg">
    <img src="docs/images/architecture-light.svg" alt="ADS-B Intelligence, Data Engineering, ML Engineering and DevOps Engineering ran on a local machine. The Google Cloud project ran on Google Cloud in November 2026, which also received ADS-B releases and the dbt warehouse. The Databricks project ran on Databricks Free Edition. GitHub Actions runs checks for the project that changed." width="100%">
  </picture>
</p>

The projects are independent. Each owns its inputs, environment and checks, and can be read or run without the others.

## Three highlights

1. **A release gate that blocks bad data.** A test release with a missing value was stopped before publication. Readers kept the last good version. [Evidence: governed release drill](gcp/04-governed-energy-data-product/docs/cloud-verification.md)
2. **Delivery with tested rollback.** A release that never became ready was rolled back automatically to the last verified one, which then passed the same check. [Evidence: continuous delivery](Devops-engineering/04-continuous-delivery/README.md#evidence)
3. **Retraining triggered by drift.** A simulated price shock raised drift alerts, and the orchestrator started training a new candidate. The approved model stayed in place. [Evidence: orchestrated retraining](Mlops-engineering/08-orchestration-dagster/evidence/m08-acceptance.md)

## Run locally

You need Linux or WSL, Python 3.12+ and [uv](https://docs.astral.sh/uv/). The tests use synthetic data and need no cloud account.

```bash
git clone https://github.com/Jiahong-Que-9527/SoloLakehouse.git
cd SoloLakehouse/Frankfurt-Airport-adsb-intelligence/01-opensky-acquisition
uv sync --locked && uv run --locked pytest
```

The same last line works in `gcp/01-european-energy-pipeline`. Each project README lists its own commands.

## Relation to AirQue

[AirQue](https://airque.org) is my separate open data project, a [quality benchmark for aircraft position data](https://github.com/airque-org/airque-benchmark). It uses data from [adsb.lol](https://adsb.lol) and shares no data with SoloLakehouse, which uses OpenSky Network data for its ADS-B project.

## Data and licence

- Code and documentation: [Apache License 2.0](LICENSE).
- Public data samples from Bundesnetzagentur, SMARD and the European Central Bank stay under their providers' terms.
- OpenSky Network data is for research and non-commercial use. Raw data is not in this repository, and summaries derived from it stay under the OpenSky terms.
- This is an independent personal project. It is not affiliated with or endorsed by the data providers or the airport's operator. Details are in [NOTICE](NOTICE).

## More

- Author: [Jiahong Que on GitHub](https://github.com/Jiahong-Que-9527) · [airque.org](https://airque.org)
- [Engineering roadmap](docs/roadmap.md) · [Project template](project-template/README.md)
- The earlier self-hosted lakehouse (Compose, Dagster, Iceberg, Trino) is archived in a [pinned snapshot](https://github.com/Jiahong-Que-9527/SoloLakehouse/tree/741e6da82cdc2cad207aa6ee707b8fb157b0174a).
