# PolicyPilot — Architecture & Delivery Plan

## Context
Build **PolicyPilot**, based on the case study at github.com/fnusatvik07/p1-policypilot. It's a compliance assistant for a bank's card-disputes team (disputes analysts and compliance officers). It answers questions about dispute rules (US Reg E and Reg Z) with version-correct, exactly quoted citations, and supports "as-of date" queries. It also applies policy change releases, resolves conflicting sources, uses real tools (business-day deadline calculator, SQL over the case database, eCFR and Federal Register APIs), and refuses when the documents don't cover a question.

**Why:** Shivani is learning cloud engineering and wants a resume-grade, production-style project she can explain end to end in interviews. It's framed honestly as a production-grade system built on a realistic bank corpus, with no real-bank branding.

**Constraints:** personal cloud account on a small budget (originally $100 of AWS credit; the platform moved to Azure on 2026-12-22, see ADR-013). The infrastructure is torn down when not in use. The timeline can stretch beyond 2–3 days, and we build fully instead of cutting scope. The current repo is a bare `uv` Python 3.11 skeleton (`main.py`, `pyproject.toml`) with no remote yet.

**Grading targets (from the case study):** correctness 35%, citations 15%, dates/versions/change feed 20%, engineering quality 15%, write-up and demo 15%. The 117 public eval questions are in `eval/questions_public.jsonl`.

## Decisions so far (each is an ADR in `docs/adr/`)
| # | Decision | Chosen | Why |
|---|---|---|---|
| 001 | Framing | Honest: "production-grade system on a realistic bank corpus" | Holds up in interviews; no fabricated real-bank records |
| 002 | Scope | Full build, no cuts; more days are OK | User choice |
| 004 | IaC | Terraform (`azurerm` + `azuread`), remote state in Azure Storage (blob lease locking) | Most in-demand, clean `destroy` |
| 007 | Agent | LangGraph; Azure OpenAI GPT through the LangChain Azure OpenAI integration | Explicit, testable state machine; checkpointing |
| 009 | Code quality | **SonarCloud** (free for public repos) run from GitHub Actions with a quality gate | No server cost |
| 012 | Agile docs | BMAD Method (PM agent → PRD, epics, stories) + Superpowers (plans, TDD, reviews) | User choice |
| 013 | Cloud | Microsoft Azure, East US 2 (replaces AWS) | User choice |
| 020 | LLM | Microsoft Foundry: Azure OpenAI GPT for generation, `text-embedding-3-small` for embeddings (replaces 014; free trial has no Claude quota) | Managed-identity auth, no API keys, paid from credit |
| 015 | Compute | Azure Container Apps (API app + event-driven ingest job) | Serverless containers, scale to zero, revisions for blue/green |
| 023 | Retrieval + KG | PostgreSQL flexible server: pgvector chunks + LightRAG graph + case DB | As-of filter = SQL WHERE; one database; the framework the case study suggests |
| 017 | UI/Auth | React (Vite) on Storage static website + Front Door Standard + WAF, Entra External ID login | Real product feel for demos |
| 021 | Environments | Local docker-compose + real **dev** and **prod** on Azure (dev by hand, prod with Terraform, ADR-024), each short-lived, with dev → prod promotion (replaces 018) | Shows a real enterprise flow; deleted after testing |
| 019 | CI/CD | GitHub Actions with OIDC (`azure/login`), no Azure DevOps | No stored cloud secrets |

ADRs 003, 005, 006, 008 and 011 (AWS), plus 014 and 018, are superseded and kept for history.

## Azure architecture (dev; prod and the deployment flow are pages 2 and 3 of the diagram)
```
Users ─► Front Door Standard (+WAF policy) ─► Storage static website (React app)
   └──► Entra External ID (login, JWT)
                │  /api/*
                ▼
       Container App: api (FastAPI + LangGraph agent) ──► Microsoft Foundry (GPT, embeddings)
                │        │                               └► eCFR / Federal Register (via NAT gateway, cached in Blob)
                │        └► PostgreSQL flexible server (pgvector, LightRAG graph, case DB)
                │
Blob Storage (raw corpus, change releases) ─► Event Grid ─► Storage queue ─► Container Apps job: ingest / apply-change-release
Key Vault (secrets, keys) · managed identities + Azure RBAC (least privilege) · Container Apps env vars (config)
Observability: Azure Monitor metrics/alerts · Log Analytics · Application Insights (OpenTelemetry) · action group alerts · Activity Log
CI/CD: GitHub ─► GitHub Actions (lint, tests, SonarCloud, checkov/tflint, terraform plan) ─► OIDC login ─► ACR ─► Container Apps revision + traffic split ─► smoke test
Cost: Cost Management budgets ($25/$50/$75) · scale to zero · stop PostgreSQL when idle · NAT optional in dev · `terraform destroy`
```
Network: one VNet with a delegated `/23` subnet for the Container Apps environment and a delegated subnet for PostgreSQL (private DNS zone). Full detail: `docs/architecture/azure-architecture-notes.md`.

## Application design (modular Python package `src/policypilot/`)
- `ingestion/`: one loader per file type (docx, pdf, html, eml, xlsx, pptx). A registry reconciler checks `dms_export.csv` and flags conflicts instead of trusting it blindly. A section-aware chunker.
- `index/`: Foundry embeddings and a pgvector repository. Chunks carry `doc_id, version, status, effective_from, effective_to, source_system`.
- `graph/`: a LightRAG graph with nodes (document, version, section, regulation, deadline, role, system) and typed edges (supersedes, cites, implements, owned_by). Built from metadata and regex-extracted regulation citations.
- `retrieval/`: hybrid search (pgvector + Postgres full-text), then the as-of/status filter, then graph expansion (linked regulations and superseding versions), then rerank.
- `tools/`: `business_days` (holiday calendar from the case DB and real data). `case_sql`: read-only DB role, SELECT-only validated by sqlglot, row and time limits. `regulations`: eCFR and Federal Register client with User-Agent, throttling and a Blob/disk cache.
- `changefeed/`: applies `changes/release-NN/events.jsonl` in order (UPSERT, RETIRE, DELETE) idempotently, respects future `effective_from`, and writes an audit log.
- `agent/`: LangGraph graph with nodes plan → retrieve/tools → version-date check → draft → **citation verifier** (each quote must appear verbatim in the cited version, otherwise repair or drop) → answer or refuse.
- `api/`: FastAPI endpoints `/ask`, `/ingest`, `/changes/apply`, `/health`. Entra External ID JWT auth, structured JSON logs, OTel traces.
- `eval/`: runs the 117 questions, writes `submission/predictions.jsonl`, and scores by question type, before and after each release.
- `frontend/`: React chat UI with an as-of date picker, citations panel and conflict notes.
- `infra/terraform/`: modules (`network, acr, container_apps, postgres, storage, frontdoor, waf, entra_apps, foundry, keyvault, eventing, observability, github_oidc, budgets`) plus `envs/dev` and a one-time `bootstrap`.
- `tests/`: unit (pytest), integration (testcontainers Postgres with pgvector).
- `.github/workflows/`: `ci.yml`, `deploy.yml`, `teardown.yml` (ADR-019).

## Docs that come out of this
- `docs/superpowers/specs/2026-12-08-policypilot-design.md`: this design, in full
- `docs/adr/001…019-*.md`: decision log, appended as we go
- `docs/architecture/policypilot-azure-architecture.drawio`: one end-to-end Azure diagram (draw.io), with `azure-architecture-notes.md`
- `docs/bmad/`: PRD, epics and stories from the BMAD PM agent (output path confirmed after install)
- `submission/`: ARCHITECTURE.md, EVAL_REPORT.md, changes_applied.md, predictions.jsonl

## Delivery sequence (after this plan is approved)
1. Write the spec, ADRs and architecture diagrams. Commit on a feature branch (`master` is the current branch; the main branch is `main`).
2. Install BMAD (`npx bmad-method install -m method -t claude-code -y`). The PM agent produces the PRD, then epics and stories, and Shivani reviews them.
3. Proposed epics: E1 repo/tooling/local dev · E2 ingestion + registry · E3 index + graph · E4 tools · E5 agent + citation verifier · E6 change feed · E7 API + UI + auth · E8 Terraform infra · E9 CI/CD + SonarCloud · E10 observability · E11 eval harness · E12 write-up + demo.
4. For each epic: `superpowers:writing-plans`, then TDD implementation, then code review. Every library API is checked with Context7 before use.
5. Deploy to Azure only for the integration and demo windows, and run `terraform destroy` in between.

## Open items to confirm later (not blocking the design)
- A public GitHub repo, so SonarCloud is free?
- A custom domain (Azure DNS + Front Door managed certificate), or the default `azurefd.net` domain?
- GPT and embedding model quota for this subscription in East US 2 (read-only check in Phase 0).

## Verification
- `uv run pytest` (unit + integration) is green, and coverage is reported to SonarCloud with the quality gate passing.
- Eval harness: per-type accuracy, citation exact-match rate and refusal correctness on the 117 questions, before and after each change release.
- `terraform validate`, `tflint` and `checkov` are clean. `terraform apply` brings up prod. In dev, a smoke test logs in through Entra External ID and asks a question at an as-of date.
- `terraform destroy` leaves no billable resources (checked in Cost Management).

## Diagram
- **End-to-end Azure architecture (draw.io, official Azure icons):** `docs/architecture/policypilot-azure-architecture.drawio`. Open it in the draw.io desktop app, at app.diagrams.net, or with the VS Code "Draw.io Integration" extension. Export PNG/SVG from there for slides and the README.
- Decision log: [docs/adr/](../../adr/README.md)
