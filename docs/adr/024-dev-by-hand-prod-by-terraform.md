# ADR-024: Build dev by hand in the portal, prod with Terraform

- **Status:** Accepted
- **Date:** 2026-12-25
- **Amends:** ADR-019 and ADR-021 (how dev is created); ADR-004 still applies to prod

## Context
The project owner is learning cloud and wants to configure every service herself. The earlier plan created both environments with Terraform, which would hide most of that work.

## Decision
- **Dev:** Shivani builds `rg-policypilot-dev` in the Azure portal, one service at a time. Claude gives the steps and values, and checks the result with read-only commands. Each step is written down in `docs/fde/dev-setup.md`.
- **Prod:** Claude writes the Terraform (`envs/prod`), based on the working dev setup plus the prod hardening. Shivani runs the first `terraform plan` and `terraform apply`. Later changes go through the pipeline after she approves them.
- **Pipeline:** on a merge to `main`, `deploy.yml` releases only the app to dev; it doesn't run Terraform there. The dev deploy identity therefore needs rights only to push images and update the container apps.
- **Teardown:** dev by deleting its resource group, prod with `teardown.yml`.

## Alternatives considered
Terraform for both: repeatable, but little hands-on practice. By hand for both: slow, easy to get wrong for prod, and no infrastructure as code to show.

## Consequences
Shivani learns each service and also shows infrastructure as code. Dev and prod can drift, because they no longer share modules, so the setup notes must stay exact and prod's plan is compared with them. Terraform is applied for the first time in prod, so that window needs extra time for fixes. Rebuilding dev after a teardown is manual work, so dev is best kept as one planned window.
