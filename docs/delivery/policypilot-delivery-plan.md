# PolicyPilot on Azure: delivery plan

- **Status:** Accepted by Shivani on 2026-12-22
- **Date:** 2026-12-22
- **Decisions it builds on:** [ADRs](../adr/README.md) · [architecture diagram](../architecture/policypilot-azure-architecture.drawio) (dev, production, deployment & SRE) · [architecture notes](../architecture/azure-architecture-notes.md)

## 1. Context
PolicyPilot is the agentic RAG + knowledge-graph compliance assistant from the P1 case study: Reg E/Z card disputes, with version- and date-correct citations. The architecture is decided. This plan describes how the rest gets built the way a senior team would work.

It covers both what gets built (the epics) and the documents each role produces. Shivani plays all the roles: Product Manager, AI Strategy Lead, Forward Deployed Engineer, DevOps/SRE and presales. Each role's docs live in their own folder.

**Split of work:**
- **Shivani:** all Azure configuration (portal first), GitHub settings, PR approvals and merges.
- **Claude:** writes code, tests, Terraform, pipelines and doc drafts, and handles branches, commits and pushes. Verifies Azure with read-only checks only (`az ... show/list`, the portal in Chrome, Context7, Microsoft Learn), never creating or changing anything.

**Facts that shape the plan:**
- **Free-trial subscription:**
  - Free trials get no Claude quota, so the LLM is **GPT only** (ADR-020).
  - The credit lasts 30 days, so Azure work happens in short deployment windows and day-to-day work is local.
- **Two real environments:** dev and prod are both deployed, briefly, and everything is deleted after testing (ADR-021).
- **Tools:** git, az, Docker, Node and uv are installed; so are Terraform and the GitHub CLI. BMAD is set up for the project.
- **Case-study data:** `reference/p1-policypilot/` (read-only): the corpus, the case DB, change releases 01–03 and 117 public eval questions.

## 2. Documents, one folder per role
Nothing in these folders exists yet. Phase 1 and later phases create them, and the brackets name the BMAD template used.

| Folder | Role | Documents |
|---|---|---|
| `docs/product/` | Product Manager | Product brief [brief] → Initiative PRD with epic map [prd] → **epics and stories** (BMAD ticket tree) → launch plan [launch] |
| `docs/strategy/` | AI Strategy Lead | AI strategy narrative [narrative] · **responsible-AI rules**: grounding, refusal, citation, PII, human-in-the-loop · model evaluation [tech-evaluation] · eval strategy and thresholds [experiment] · AI risk register · cost model [business-case] |
| `docs/architecture/` | Architect | Diagram, notes and ADRs (exist) · architecture spine [arch-spine] · per-epic tech designs [arch-epic] · security review [security-review] |
| `docs/sre/` | DevOps / SRE | Deployment strategy · SLOs and error-budget policy · alert catalogue · incident runbooks · postmortem template [postmortem] · release and rollback procedure |
| `docs/fde/` | Forward Deployed Engineer | Deployment runbook · environment bring-up and teardown · onboarding and integration guide · troubleshooting · production readiness review [production-readiness] |
| `docs/presales/` | Presales / Solutions | Customer-facing solution design [solution-design] · value/ROI case [business-case] · demo script · security and compliance FAQ · discovery questionnaire |
| `docs/engineering/plans/` | Developer | One implementation plan per epic (Superpowers) |
| `docs/delivery/` | Delivery lead | This plan, plus a progress log |

## 3. How epics and stories are made and built
1. **Epics:** the PM agent (John, `bmad-agent-pm`) turns the brief into the **Initiative PRD**, whose epic map lists E1–E12 (section 4) with outcomes and guardrails. Shivani reviews and accepts it.
2. **Stories:** the PO agent (Sofia, `bmad-agent-po`) splits each epic into **story tickets** with acceptance criteria, under `docs/product/<initiative>/tickets/`. We do one epic at a time, just before building it.
3. **Plan:** `superpowers:writing-plans` writes the epic's implementation plan in `docs/engineering/plans/`. Shivani approves it.
4. **Build:** a `feat/<epic>` branch and test-driven development. Context7 is checked before any library API is used.
5. **Verify:** tests, lint and coverage pass, then a code review.
6. **Ship:** Claude commits and pushes the branch. Shivani reviews the PR and merges it once CI is green.

## 4. Epics (the PRD's epic map, refined in Phase 1)
| Epic | What it delivers | Phase |
|---|---|---|
| E1 | Repo, tooling, local dev (docker-compose Postgres + pgvector), CI | 2 |
| E2 | Ingestion: loaders per file type, registry reconciler, section-aware chunker | 3 |
| E3 | Index and graph: embeddings in pgvector, LightRAG knowledge graph, hybrid as-of retrieval | 3 |
| E4 | Tools: business-day deadlines, read-only case SQL, eCFR / Federal Register client | 4 |
| E5 | Agent: LangGraph flow with version-date check and citation verifier, answer or refuse | 4 |
| E6 | Change feed: release-01..03 applied idempotently, with an audit log | 5 |
| E7 | API + UI + auth: FastAPI, React chat with as-of picker and citations, Entra External ID | 5 |
| E8 | Azure infrastructure: dev built by hand in the portal, prod with Terraform (`envs/prod`) | 6 |
| E9 | CI/CD: `ci.yml`, `deploy.yml` (dev → approval → prod), `teardown.yml` | 6 |
| E10 | Observability and SRE: OpenTelemetry, alerts, SLO workbook, runbooks | 6 |
| E11 | Eval harness: 117 questions, per-type scores, before and after each release | 4 → 7 |
| E12 | Write-up, presales, FDE docs, demo | 7 |

## 5. Phases

### Phase 0: Foundations (Shivani, guided one step at a time)
- [x] Architecture: diagram (dev, prod, deployment & SRE), notes, ADRs 001–024
- [x] GPT-only decision recorded (ADR-020), labels updated
- [x] Install Terraform and the GitHub CLI (`winget`)
- [x] Create a public GitHub repo with a starter `main`; all work arrives by pull request
- [x] BMAD project setup: output folder `docs/product`, initiative `policypilot`
- [x] Project `CLAUDE.md` with the working rules
- [ ] Azure: a Cost Management budget ($25 / $50 / $75), resource providers registered, GPT and embedding quota checked (read-only by Claude)

### Phase 1: Strategy and product docs (before any code)
- **AI Strategy Lead:**
  - Strategy narrative and responsible-AI rules.
  - Model evaluation, and eval thresholds tied to the grading weights (correctness 35%, citations 15%, dates/versions 20%, engineering 15%, write-up 15%).
- **PM:** brief → Initiative PRD → epic map. Stories for E1 come only.
- **Architect:** the architecture spine, built on the ADRs.
- **DevOps/SRE:** the deployment strategy and SLO draft (section 6), written into `docs/sre/`.

### Phase 2: Local foundation (E1)
A `src/policypilot/` package with uv, ruff, pytest and pre-commit. Local Postgres via docker-compose. `ci.yml` with lint, tests and SonarCloud. A script that copies the case data into the gitignored `data/`.

### Phase 3: Ingestion, index and graph (E2, E3)

### Phase 4: Tools, agent, eval baseline (E4, E5, E11)

### Phase 5: Change feed, API, UI, auth (E6, E7)

### Phase 6: Azure, CI/CD, observability (E8, E9, E10)
- **Shivani's one-time bootstrap (portal):**
  - `rg-policypilot-bootstrap` with the Terraform state storage account.
  - The `id-gh-plan`, `id-gh-deploy-dev` and `id-gh-deploy-prod` identities, each with a federated credential and its roles.
  - The External ID tenant, and the GitHub Environments `dev` and `prod` (`prod` with a required reviewer).
- **Shivani builds dev** in the portal, one service at a time, with Claude's steps (ADR-024). She also runs the first `terraform apply` for prod.
- **Claude writes:** the Terraform modules and `envs/prod`, the three workflows, and the OpenTelemetry wiring.
- **Windows:**
  1. A dev window first.
  2. Then a short prod window (a day or two), with an approved promotion.
  3. Then teardown: `teardown.yml` for prod, and deleting the resource group for dev.

### Phase 7: Hardening and outward-facing docs (E11, E12)
- **Engineering:** eval reports and a security review.
- **FDE docs** and **presales docs**.
- **Submission:** the `submission/` files and the demo recording.

## 6. Deployment strategy and SRE plan
The details live in the [architecture notes](../architecture/azure-architecture-notes.md) and on page 3 of the diagram. This section is the plan to build them.

**Deployment strategy (DevOps):**
- **Branching:** trunk-based. Short-lived `feat/*` branches, every change reaches `main` through a pull request that Shivani reviews and merges. No branch rules are enforced on GitHub.
- **CI on every PR:**
  - Lint, tests and coverage, then the SonarCloud gate.
  - Terraform `fmt`, `validate`, tflint and checkov.
  - `terraform plan` for prod with a read-only identity.
- **Build once, promote:** one Docker image per commit, tagged with the git SHA. Prod gets the same image through `az acr import`; it's never rebuilt.
- **Dev deploys automatically on merge:**
  1. A new revision at 0% traffic.
  2. A smoke test, then the `eval` Container Apps job with 20 questions (ADR-022).
  3. Traffic shifted to 100%.
- **Prod deploys with a human gate:**
  1. The full 117-question eval passes on dev, then a required reviewer approves.
  2. `terraform apply`.
  3. A new revision at 0%, and a smoke test through Front Door.
  4. A **canary**: 10% of traffic for 15 minutes while alerts are watched.
  5. Then 100%, or a rollback to the previous revision.
- **No secrets:** OIDC federated identities, one per environment, each scoped to its own resource group.
- **Ownership:** Terraform owns infrastructure, and the workflow owns app rollouts.

**SRE plan:**
- **SLOs (proposed, finalized in Phase 1):** 99.5% availability of `/ask`, p95 latency under 10 s, and at least 95% grounded answers (measured by the eval harness).
- **Error-budget policy:** when the budget is burned, feature deploys stop and the fixes go first.
- **Signals:**
  - An App Insights availability test through Front Door.
  - Alert rules on 5xx rate, latency, failed ingest jobs, and database CPU and storage.
  - Traces for every LangGraph step.
- **Response:** alert → action group (email) → runbook in `docs/sre/` → rollback if needed → blameless postmortem.
- **Dashboard:** an Azure Monitor Workbook with SLO burn, traffic, errors, token usage and cost.
- **Game day:** in the prod window, break something on purpose (scale the API to a failing revision), then practice detecting it, rolling back and writing the postmortem.

## 7. Verification, per phase
- **Docs:** each doc is validated with BMAD (`bmad-facilitate validate`) and accepted by Shivani.
- **Code:** `uv run pytest` green, ruff clean, SonarCloud gate passing, and CI green on the PR.
- **Eval:** per-type accuracy, citation exact-match and refusal correctness on the 117 questions, compared with the previous run.
- **Infra:** `terraform validate`, tflint and checkov clean. The dev and prod deploys succeed, and the smoke test signs in through External ID and gets an answer for an as-of date.
- **Cost:** after teardown, `az resource list` for each environment's resource group is empty, and Cost Management shows spend under the budget.

## 8. Next step
Shivani accepted the [product brief](../product/initiative-policypilot/brief-policypilot/brief-policypilot.md) and the [Initiative PRD](../product/initiative-policypilot/prd-policypilot/prd-policypilot.md). The E01 stories come next.
