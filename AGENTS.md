# AGENTS.md — rules for every agent working in this repository

Cloud work stays within the free tier and trial credits; any billable operation needs the owner's explicit approval.

Applies to every project in this repository that touches Google Cloud —
today `gcp/`, later anything G02–G06 creates — and to every agent that
reads this file.

## GCP cost gate (mandatory, non-overridable)

The GCP billing account `<BILLING_ACCOUNT_ID>` is on a **Free Trial**
(€269 initial credit, expires 2027-02-11). The owner's standing order:

**Use only the free tier and eligible, remaining Free Trial credits.
No out-of-pocket charges. If the SKU coverage, remaining credits, or
trial validity cannot be verified, do not run the billable operation.
Approval under this gate does not allow charges beyond the trial.**

### Do not execute

- Operations with SKUs the trial credits do not cover (check the console's
  “What your credits cover” list), or with expected costs beyond the
  remaining credits.
- Spend commitments, billing upgrades, auto-renewal, or quota changes
  that move usage into paid territory.
- Provisioning billable resources that could outlast the trial without
  a teardown plan. Verify their removal before credits expire or run out.

### Always ask before

- Services that provision billable infrastructure even at small scale,
  **only if trial coverage is verified**:
  Cloud NAT, idle external static IPs, load balancers, VPN/Interconnect,
  GPU or TPU attachments, Cloud Composer, Vertex AI billable training or
  online prediction beyond its free tier
- Bulk work that could burn credits quickly: large backfills, repeated
  large BigQuery scans, cross-region or intercontinental data transfer,
  long-running or high-concurrency compute

### No approval needed

Read-only operations (list/describe/get, billing reports, logs) and
day-to-day operations that stay well inside free tier and credits — the
current G01 shape (Cloud Run job runs, batch BigQuery loads, small
registry storage, one scheduled job) is exactly that.

### How to ask

In one message, state: the resource and SKU, the expected cost at list
price (per run and per month), whether credits cover it, and the exact
command you intend to run. Proceed only on an explicit yes from the
owner. If the scope changes, ask again. Sub-agents, background tasks and
auto-approve modes must not bypass this gate; when in doubt, stop and
ask.
