# DevOps Delivery Engineering

Take one small data service from a code change to a verified deployment, and recover it when a release goes wrong.

**Status:** in November 2026, Docker Compose verified release and rollback, and a local single-node k3d cluster verified GitOps and recovery. The service uses synthetic audit data.

**Delivered**

- A locked development setup and a container image that is scanned before it is published to GitHub's registry.
- Deployment by image digest from a release manifest, with automatic rollback.
- GitOps with Argo CD, including drift correction and a reverted release.
- Metrics, alerts and three recovered incident drills.
- A template that onboarded a second service with its own image and identity.

**Run the tests** (Python 3.12+ and uv)

```bash
cd Devops-engineering/reference-service
uv sync --locked && uv run --locked pytest
```

## Evidence

[D01](01-reproducible-development/README.md#evidence) · [D02](02-containerized-application/README.md#evidence) · [D03](03-continuous-integration/README.md#evidence) · [D04](04-continuous-delivery/README.md#evidence) · [D05](05-kubernetes-gitops/README.md#evidence) · [D06](06-observability-reliability/README.md#evidence) · [D07](07-devops-platform-factory/README.md#evidence)

D01–D07 are implemented and accepted with recorded evidence (D01–D02 accepted 2026-11-22 on a fresh GitHub checkout). The delivery path is complete end to end: reproducible development, container, CI with supply-chain checks, manifest-driven deploy with verified rollback, GitOps reconciliation drills, monitored incident drills, and a template that onboarded a second service with its own identity.

## Service and environment

- This project owns its application, data contract, test inputs, release assets and acceptance evidence within `Devops-engineering/`. D01–D07 build on one another inside this project.
- The [reference service](reference-service/README.md) defines the response contract and the synthetic audit fixtures used throughout the roadmap.
- WSL2 Ubuntu is the development and deployment environment. GitHub-hosted Actions run CI, and GHCR distributes the images. Releases and incidents demonstrate local engineering behavior and measured recovery in WSL.

## Projects

1. [D01 · Reproducible development](01-reproducible-development/README.md) — bring up and test the service from a fresh checkout.
2. [D02 · Containerized application](02-containerized-application/README.md) — run the service from a container image with external inputs.
3. [D03 · Continuous integration](03-continuous-integration/README.md) — verify changes and publish a traceable image.
4. [D04 · Continuous delivery](04-continuous-delivery/README.md) — deploy an approved image and prove rollback.
5. [D05 · Kubernetes and GitOps](05-kubernetes-gitops/README.md) — reconcile the deployment from Git and exercise drift handling.
6. [D06 · Observability and reliability](06-observability-reliability/README.md) — detect and recover from controlled incidents.
7. [D07 · DevOps platform factory](07-devops-platform-factory/README.md) — use the established delivery path to onboard a second service.

Read the [delivery plan](docs/delivery-plan.md) for sequencing and open decisions, and the [evidence guide](docs/evidence-guide.md) before recording a phase result.

## Layout

The numbered projects own phase-specific designs and delivery assets. The service source, fixtures and tests live in one place under `reference-service/`. Two [GitHub Actions workflows](../.github/workflows/devops-service.yml), one per service, run the checks, build the images and publish them. Empty `.gitkeep` files mark directories reserved for implementation.
