# ADR-019: CI/CD: GitHub Actions with OIDC to Azure

- **Status:** Accepted
- **Date:** 2026-12-22
- **Amended:** 2026-12-22 by ADR-021. `deploy.yml` deploys to dev, then promotes the same image to prod behind GitHub Environment `prod` (required reviewer), using `az acr import`, a 0% revision and a 10% → 100% canary with rollback. The deploy identity is split into `id-gh-deploy-dev` (subject `environment:dev`, scoped to `rg-policypilot-dev`) and `id-gh-deploy-prod` (subject `environment:prod`, scoped to `rg-policypilot-prod`). `ci.yml` plans both environments, and `teardown.yml` takes the environment as an input.
- **Amended:** 2026-12-25 by ADR-022, which adds the evaluation job as a release gate.
- **Amended:** 2026-12-25 by ADR-024: dev is built by hand in the portal; Terraform creates prod only.

## Context
The code is on GitHub. We need CI on every pull request, deploys to Azure, and teardown, with no long-lived cloud secrets in GitHub. Azure DevOps isn't used.

## Decision
Three GitHub Actions workflows:
1. **`ci.yml`** (on pull request): lint and unit tests, React build, SonarCloud scan, `terraform fmt -check`, `validate`, tflint and checkov, then `terraform plan` using a **read-only** identity.
2. **`deploy.yml`** (push to `main`, GitHub Environment `dev`):
   1. `azure/login` (OIDC).
   2. Build the image and push it to ACR, tagged with the commit SHA.
   3. `terraform apply`.
   4. `az containerapp update` to roll out the new image as a new revision, then shift traffic.
   5. Upload the React build to `$web`.
   6. Smoke test.
3. **`teardown.yml`** (manual `workflow_dispatch`, Environment `dev`): `terraform destroy`.

Authentication uses workload identity federation. Two user-assigned managed identities live in the bootstrap resource group, each with a federated credential (issuer `https://token.actions.githubusercontent.com`, audience `api://AzureADTokenExchange`):
- **`id-gh-plan`:** subject `repo:<owner>/<repo>:pull_request`. Reader on the subscription, plus blob data access to the state container.
- **`id-gh-deploy`:** subject `repo:<owner>/<repo>:environment:dev`. Contributor plus a constrained Role Based Access Control Administrator, so Terraform can create role assignments for the managed identities.

Jobs declare `permissions: id-token: write`. Terraform uses the same OIDC token through `ARM_USE_OIDC=true`, `ARM_CLIENT_ID`, `ARM_TENANT_ID` and `ARM_SUBSCRIPTION_ID`. The client, tenant and subscription IDs aren't secrets and are stored as GitHub Environment variables.

**Who owns what:**
- **Terraform** owns all infrastructure. The container app's image and traffic weights are in `lifecycle { ignore_changes }`.
- **The deploy workflow** owns app rollouts (new revision, then shift traffic).

This way the two never fight over the same settings.

## Alternatives considered
Azure DevOps Pipelines: equally supported, but it's a second platform when the code already lives on GitHub. Stored service-principal secrets (`AZURE_CREDENTIALS`): long-lived secrets that need rotating. Terraform owning the image tag too: every deploy becomes an infra apply, and blue/green traffic shifts would fight Terraform.

## Consequences
No cloud secrets in GitHub. A future `prod` is one more GitHub Environment, with its own federated credential subject and a required-reviewer protection rule. The bootstrap resources (state storage and the two identities) are created by hand once, before the first pipeline run.
