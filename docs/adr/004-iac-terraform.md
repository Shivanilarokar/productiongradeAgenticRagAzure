# ADR-004: Infrastructure as code: Terraform

- **Status:** Accepted
- **Date:** 2026-12-08

## Context
All Azure resources must be reproducible and destroyable on demand, for both dev and prod.

## Decision
Terraform with the `azurerm` provider, plus `azuread` for Entra app registrations:
- **Layout:** reusable modules under `infra/terraform/modules`, and one root per environment under `infra/terraform/envs` (`dev`, `prod`).
- **State:** remote state in an Azure Storage blob container (`azurerm` backend, OIDC + Entra auth, locking by blob lease), with one state key per environment. The storage account sits in the permanent bootstrap resource group.
- **CI:** Terraform runs from GitHub Actions (ADR-019).

## Alternatives considered
Bicep: Azure-native, but less transferable as a skill. ARM templates: verbose. Pulumi: smaller community.

## Consequences
`terraform destroy` is the teardown. tflint and checkov run in CI.
