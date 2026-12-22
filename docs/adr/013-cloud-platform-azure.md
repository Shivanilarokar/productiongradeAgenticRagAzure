# ADR-013: Cloud platform: Microsoft Azure

- **Status:** Accepted
- **Date:** 2026-12-22

## Context
PolicyPilot needs a cloud platform for hosting, data, AI models, identity, CI/CD targets and operations. The project owner is building Azure skills.

## Decision
Build the full platform on Azure, in **East US 2**, with one resource group per environment (dev and prod, ADR-021). The end-to-end design is in `docs/architecture/policypilot-azure-architecture.drawio` (pages: dev, production, deployment & SRE), with the explanation in `docs/architecture/azure-architecture-notes.md`. CI/CD uses GitHub Actions, not Azure DevOps (ADR-019).

## Alternatives considered
Multi-cloud: more to learn and pay for, with no showcase benefit.

## Consequences
Terraform (ADR-004) is the only way infrastructure is created. The service choices are recorded in ADRs 015–017, 020 and 021.
