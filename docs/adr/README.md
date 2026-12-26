# Architecture Decision Records

| ADR | Title | Status |
|---|---|---|
| [001](001-project-framing.md) | Project framing | Accepted |
| [002](002-scope.md) | Scope: full build, no cuts | Accepted |
| [004](004-iac-terraform.md) | Infrastructure as code: Terraform | Accepted |
| [007](007-agent-langgraph.md) | Agent framework: LangGraph | Accepted |
| [009](009-code-quality-sonarcloud.md) | Code quality: SonarCloud | Accepted |
| [012](012-process-bmad-superpowers.md) | Process: BMAD Method + Superpowers | Accepted |
| [013](013-cloud-platform-azure.md) | Cloud platform: Microsoft Azure | Accepted |
| [014](014-llm-microsoft-foundry.md) | LLM provider: Microsoft Foundry | Superseded by 020 |
| [015](015-compute-container-apps.md) | Compute: Azure Container Apps | Accepted |
| [016](016-retrieval-postgres-flexible-server.md) | Retrieval and knowledge graph on Azure Database for PostgreSQL | Superseded by 023 |
| [017](017-ui-react-entra-external-id.md) | Interface: React web app with Entra External ID | Accepted |
| [018](018-environments-and-cost-azure.md) | Environments and cost control on Azure | Superseded by 021 |
| [019](019-cicd-github-actions-oidc.md) | CI/CD: GitHub Actions with OIDC to Azure | Accepted |
| [020](020-llm-azure-openai-gpt.md) | LLM provider: Azure OpenAI GPT in Microsoft Foundry | Accepted |
| [021](021-environments-dev-and-prod.md) | Environments: real dev and prod, short-lived, with promotion | Accepted |
| [022](022-evaluation-container-apps-job.md) | Evaluation: a Container Apps job as the release gate | Accepted |
| [023](023-knowledge-graph-lightrag.md) | Knowledge graph and retrieval: LightRAG on PostgreSQL | Accepted |
| [024](024-dev-by-hand-prod-by-terraform.md) | Build dev by hand in the portal, prod with Terraform | Accepted |

New decisions are appended as `NNN-slug.md`. Superseded ADRs keep their file, with Status set to `Superseded by ADR-NNN`.
