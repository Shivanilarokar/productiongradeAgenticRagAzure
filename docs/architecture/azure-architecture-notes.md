# PolicyPilot on Azure: what goes where, and why

Diagram: [policypilot-azure-architecture.drawio](policypilot-azure-architecture.drawio). Open it in draw.io (diagrams.net) or in VS Code with the Draw.io Integration extension. The icons come from draw.io's built-in Azure library.

The file has **three pages** (tabs at the bottom of draw.io):
1. **DEV environment**: the cheapest version that still works end to end.
2. **PRODUCTION environment**: the same system, hardened (private network, Premium edge, zone-redundant database).
3. **Deployment & SRE**: how a code change moves from a pull request to dev to production, and how production is operated.

The request path below describes dev; the production differences are in [Dev vs production](#dev-vs-production).

Region: **East US 2**. It has broad Microsoft Foundry model availability and supports Front Door Private Link, so the production upgrade path stays open.

## Request path (numbers match the diagram)

1. **Analyst → Azure Front Door (Standard).** Front Door is the global edge: TLS, CDN caching and routing. A **WAF policy** is attached to it. On the Standard tier it supports custom rules and rate limiting only; Microsoft-managed rule sets (OWASP-based DRS) and bot protection need Premium.
   - `/*` goes to the **Storage static website** (`$web` container), which serves the React build.
   - The browser signs in with **Microsoft Entra External ID** (an external tenant, MSAL in React) and receives a JWT.
2. **`/api/*` → Container App (API).** Front Door Standard reaches the app over its public HTTPS ingress. The app accepts only requests from *our* Front Door, by checking the `X-Azure-FDID` header.
3. **FastAPI validates the JWT** against the External ID tenant's signing keys.
4. **The LangGraph agent calls Microsoft Foundry:** an Azure OpenAI **GPT chat model** for reasoning, and `text-embedding-3-small` for embeddings (GPT only: free-trial subscriptions have no Claude quota, ADR-020). It authenticates with its **managed identity** (Entra token), so no API key is stored anywhere.
5. **The agent queries PostgreSQL flexible server:** the as-of-date filter, **pgvector** similarity search and **Apache AGE** graph traversal (Cypher), all in one database.
   - Tool calls to the eCFR / Federal Register APIs leave through the **NAT gateway**.

## Ingest path

Blob Storage (corpus and change releases) → **Event Grid** `BlobCreated` → **Storage queue** → an **event-driven Container Apps job**. A KEDA `azure-queue` scale rule starts one job run per message. The job chunks the text, embeds it with Foundry, and upserts chunks and graph edges into PostgreSQL.

## Evaluation path (ADR-022)

Evaluation runs in a **Container Apps job, `eval`**, next to the API and from the same image. It runs inside the network because the database is private. Azure Monitor doesn't run it; it only receives the scores.

- **Every deploy to dev:** GitHub Actions starts the job with 20 questions. Traffic moves only if it passes.
- **Before and after each change release, and before a prod promotion:** the job runs all 117 questions.
- **Live:** the API checks each answer's quotes against the cited text and sends the score to Application Insights.
- **Results:** full reports go to Blob Storage; summary scores go to Application Insights.

## AWS → Azure mapping

| AWS (old) | Azure (new) | Why this choice |
|---|---|---|
| CloudFront | Azure Front Door Standard | Global edge CDN + TLS + path routing in one service |
| AWS WAF | WAF policy on Front Door | Attached at the edge, before traffic reaches the origin |
| S3 static website + OAC | Storage account static website | Cheapest way to host a React build |
| Cognito user pool | Microsoft Entra External ID | Azure AD B2C has not been sold to new customers since 1 May 2025; External ID is its successor |
| IGW + ALB + ECS Fargate service | Container Apps (built-in ingress) | Serverless containers with managed ingress and scale to zero; no load balancer to run |
| ECS Fargate tasks (ingest) | Container Apps jobs (event-driven) | Run-to-completion containers, started by queue messages |
| Step Functions + EventBridge | Event Grid → Storage queue → job | Same "file lands, so ingest runs" flow, with fewer moving parts |
| NAT gateway | Azure NAT Gateway | Fixed outbound IP. Optional in dev: Container Apps has outbound access without it |
| Aurora PostgreSQL Serverless v2 + pgvector | PostgreSQL flexible server (Burstable B1ms) + `vector` + `age` | pgvector for vectors and Apache AGE for a real graph (Cypher), both supported extensions |
| Bedrock (LLM + Titan embeddings) | Microsoft Foundry (Azure OpenAI GPT + `text-embedding-3-small`) | Chat and embeddings in one resource, paid from Azure credit |
| Secrets Manager + KMS | Key Vault | One service covers both secrets and keys |
| IAM task roles | Managed identities + Azure RBAC | Each app/job gets an identity with only the roles it needs |
| CodePipeline / CodeBuild | GitHub Actions | The code already lives on GitHub; OIDC federated credentials mean no cloud secrets in GitHub |
| ECR | Azure Container Registry (Basic) | Private image registry; the apps pull with managed identity (AcrPull) |
| CodeDeploy blue/green | Container Apps revisions + traffic split | Built-in: shift 0→100% between revisions, instant rollback |
| CloudWatch logs/metrics/alarms | Azure Monitor + Log Analytics workspace | The environment streams logs to the workspace |
| X-Ray (ADOT) | Application Insights (OpenTelemetry) | Distributed traces for LangGraph steps |
| SNS (alerts) | Monitor action group (email) | Alert destination |
| CloudTrail | Activity Log | Control-plane audit |
| AWS Budgets | Cost Management budgets | Alerts at $25 / $50 / $75 |

## Dev vs production

Same services, same request flow, same Terraform modules. Only the settings in `envs/dev` and `envs/prod` differ. Both environments are really deployed, each for a short window, then destroyed.

| Area | DEV (`rg-policypilot-dev`) | PRODUCTION (`rg-policypilot-prod`) | Why prod is different |
|---|---|---|---|
| Edge | Front Door **Standard**, custom WAF rules | Front Door **Premium**: managed DRS (OWASP) rules, bot protection, custom domain | Managed rules are Premium-only |
| API reachability | Public ingress, locked to our Front Door (`X-Azure-FDID`) | **Internal** Container Apps environment, public access disabled, reached by Front Door over **Private Link** | Nothing in prod is reachable from the internet except Front Door |
| Compute | Scale to zero | Min 2 replicas, **zone-redundant** environment | No cold starts; survives losing one zone |
| Database | Burstable B1ms, stopped when idle | General Purpose with a **zone-redundant HA standby** (synchronous replication, automatic failover) | No data loss if a zone fails |
| PaaS access | Public endpoints, locked by RBAC | **Private endpoints** (Key Vault, Blob + Queue, Foundry, Container Registry) + private DNS zones | Traffic stays on the private network |
| Registry | ACR Basic | ACR **Premium** (needed for private endpoints) | |
| Outbound | NAT optional | NAT gateway on | Fixed IP for the regulator APIs |
| Security | Basics | Defender for Cloud, Key Vault purge protection, MFA on sign-in | |
| Storage redundancy | LRS | ZRS | Copies in 3 zones |
| Logs | 30 days | 90 days | Audit and incident review |
| Releases | Automatic on merge | **Manual approval** (GitHub Environment `prod`, required reviewer), canary 10% → 100% | A human gate before customer impact |

In a real enterprise, prod would also live in its **own subscription** (landing zone), not just its own resource group. A free trial has one subscription, so we separate by resource group and say so honestly.

## How a deployment happens (DevOps)

Page 3 of the diagram, in words:

1. **Pull request** (`ci.yml`): lint, unit tests, SonarCloud quality gate, then Terraform checks (`fmt`, `validate`, tflint, checkov). Last comes `terraform plan` for dev **and** prod with a read-only identity, so reviewers see the infrastructure change before merging. Nothing is written to Azure.
2. **Merge to `main` → dev** (`deploy.yml`, GitHub Environment `dev`, automatic):
   1. Build the Docker image **once**, tagged with the git SHA, and push it to the dev registry.
   2. `terraform apply` for `envs/dev`.
   3. Create a new Container Apps revision at 0% traffic.
   4. Run a smoke test, then start the `eval` job with 20 questions.
   5. If it passes, shift traffic to 100%.
3. **Promote to prod** (same workflow, GitHub Environment `prod`):
   1. The full 117-question eval has passed on dev, and the job waits until a **required reviewer approves** in GitHub.
   2. `az acr import` copies the **same image** (same SHA, not rebuilt) into the prod registry.
   3. `terraform apply` for `envs/prod`, then a new revision at 0%.
   4. Run a smoke test through Front Door.
   5. **Canary:** 10% of traffic for 15 minutes while alerts are watched, then 100%. Any alert means traffic goes back to the previous revision (rollback takes seconds).
4. **Teardown** (`teardown.yml`, manual): `terraform destroy` for one environment at the end of its window.

Core DevOps rules shown here: build once and promote the same artifact; no cloud secrets (OIDC federated identities, one per environment); Terraform owns infrastructure and the workflow owns app rollouts; every prod change passes dev first.

## How production is run (SRE)

- **SLOs (proposed targets):** 99.5% availability of `/ask`, p95 latency under 10 s, and at least 95% of answers grounded (every citation's quote found verbatim in the cited version, measured by the eval harness).
- **Error budget:** 99.5% allows about 3.6 hours of failure a month. If the budget is burned, feature deploys stop and the fixes go first.
- **Signals:** an App Insights **availability test** hits Front Door every few minutes. Alert rules fire on 5xx rate, latency, failed job runs and database CPU/storage. The OpenTelemetry traces show which LangGraph step was slow.
- **Response:** alert → action group (on-call email) → runbook in `docs/sre/` (diagnose, mitigate, roll back) → blameless postmortem with action items.
- **Dashboard:** an Azure Monitor Workbook showing SLO burn, traffic, errors, token usage and cost.

## Cost notes for a small budget

- **Front Door** is billed by the hour against its monthly base fee: Standard is about $35/month (dev) and Premium about $330/month (prod, roughly $11 a day). The prod window should be **a day or two**, not weeks.
- **Prod also costs more per hour** for the HA database (two servers), ACR Premium, always-on replicas and private endpoints. Check the Azure pricing calculator before each prod window. Both environments come out of the trial credit.
- The **NAT gateway** also bills hourly; leave it out in dev unless you need a fixed egress IP.
- PostgreSQL B1ms can be **stopped** between work sessions. Container Apps scale to zero.
- Each environment is one resource group, so teardown is `terraform destroy` (or, as a last resort, "delete resource group").
- To verify at build time: Front Door Premium Private Link to the Storage static website origin, and Event Grid delivery to a private Storage queue (managed identity + trusted-services exception).

## Sources (Microsoft Learn)

- Azure AD B2C end of sale: https://learn.microsoft.com/azure/active-directory-b2c/faq#general
- Apache AGE on PostgreSQL flexible server: https://learn.microsoft.com/azure/postgresql/azure-ai/generative-ai-age-overview
- Container Apps jobs (event-driven, Storage queue rule): https://learn.microsoft.com/azure/container-apps/jobs
- Front Door Premium + Private Link to Container Apps: https://learn.microsoft.com/azure/container-apps/how-to-integrate-with-azure-front-door
- WAF tier comparison (managed rules = Premium only): https://learn.microsoft.com/azure/networking/design-guide/web-application-firewall
- Front Door pricing tiers: https://learn.microsoft.com/azure/frontdoor/understanding-pricing
- Claude needs a paid subscription (why we use GPT): https://learn.microsoft.com/azure/foundry/foundry-models/how-to/use-foundry-models-claude#subscription-type-and-region-support
- NAT gateway with Container Apps: https://learn.microsoft.com/azure/container-apps/networking
