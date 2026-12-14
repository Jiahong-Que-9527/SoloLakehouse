# Cost policy

Cloud work in this repository prefers the free tier.

## Rules

- Prefer free-tier services and configurations.
- Do not leave high-cost always-on resources running. That includes Cloud NAT, idle external static IP addresses, load balancers, VPN or Interconnect, GPU or TPU attachments, Cloud Composer, and always-on virtual machines.
- Confirm expected cost before batch jobs, large backfills, repeated large queries, cross-region transfer, and long-running or high-concurrency compute.
- Tear down temporary environments when the work is finished. Do not provision billable resources without a teardown plan.

Read-only checks and small day-to-day jobs that stay inside the free tier do not need a separate cost confirmation. If a plan shows an unexpected billable resource, stop and confirm cost before applying it.
