# ADR-021: Environments: real dev and prod, short-lived, with promotion

- **Status:** Accepted
- **Date:** 2026-12-22
- **Supersedes:** ADR-018
- **Amended:** 2026-12-25 by ADR-024: dev is built by hand in the portal; Terraform creates prod only.

## Context
The project owner wants to observe a real enterprise setup: two environments, a pipeline that promotes between them, and production-grade operations (DevOps and SRE). The project won't run month to month. It's built, tested, demonstrated, and then everything is deleted.

## Decision
- **local:** docker-compose (Postgres with pgvector) plus real Foundry calls, for day-to-day development.
- **dev:** `rg-policypilot-dev`, Terraform `envs/dev`, the cheapest settings that still work (page 1 of the diagram).
- **prod:** `rg-policypilot-prod`, Terraform `envs/prod`, hardened (page 2):
  - Front Door Premium with managed WAF rules, and Private Link to an internal Container Apps environment;
  - private endpoints for the PaaS services;
  - a zone-redundant PostgreSQL HA standby and min 2 zone-redundant replicas;
  - ACR Premium, Defender for Cloud and ZRS storage.
- **Promotion:** the same modules serve both environments, and only the tfvars differ. Each environment has its own state key (`dev.tfstate`, `prod.tfstate`) in the bootstrap storage account.
- **Windows:** both environments run only during short deployment windows (prod for a day or two), then `teardown.yml` destroys them.
- **Cost guards:** budget alerts at $25 / $50 / $75. In dev, Container Apps scale to zero, PostgreSQL is stopped when idle, and the NAT gateway is optional.
- **Bootstrap:** the state storage account and the GitHub OIDC identities live in a permanent `rg-policypilot-bootstrap`, deleted only at the very end.

## Alternatives considered
Dev only, with prod as a document: cheaper, but it doesn't show promotion or production operations. Separate subscriptions per environment: the enterprise norm, but a free trial has one subscription. It's documented as the real-world choice.

## Consequences
Prod costs far more per hour than dev (mostly Front Door Premium's base fee and the HA database), so prod windows are short and planned. The trial credit lasts 30 days; after that the subscription must be upgraded to pay-as-you-go to keep running anything.
