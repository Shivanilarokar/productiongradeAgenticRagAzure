# ADR-018: Environments and cost control on Azure

- **Status:** Superseded by ADR-021 (dev and prod both deployed)
- **Date:** 2026-12-22

## Context
The budget is small, and cloud resources are only needed in bursts.

## Decision
- **Local first:** day-to-day development is local, with docker-compose running a PostgreSQL image that has pgvector and AGE, plus real Foundry calls.
- **One `dev` environment:** Azure has one `dev` environment (its own resource group) parameterized by tfvars, so staging and prod are config only.
- **Budget alerts:** Cost Management budgets alert at $25, $50 and $75.
- **Cheap dev settings:**
  - Container Apps scale to zero.
  - PostgreSQL is stopped when idle.
  - The NAT gateway is off by default (Container Apps has outbound access without it).
  - Front Door stays on Standard.
- **Teardown:** infrastructure is destroyed between deployment windows with `terraform destroy`. The Terraform state storage account and the GitHub OIDC identities live in a separate, permanent `rg-policypilot-bootstrap` that is never destroyed.

## Alternatives considered
An always-on multi-environment setup.

## Consequences
Spin-up time for each deployment window. The data load is scripted. Front Door's fixed fee is charged for each month it exists, so destroy it when not demoing.
