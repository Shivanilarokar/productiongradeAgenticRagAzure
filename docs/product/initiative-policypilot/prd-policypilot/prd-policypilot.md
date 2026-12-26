---
title: "PolicyPilot"
template: prd
status: accepted
created: "2026-12-22"
updated: "2026-12-25"
sources:
  - docs/product/initiative-policypilot/brief-policypilot/brief-policypilot.md
  - docs/delivery/policypilot-delivery-plan.md
  - docs/superpowers/specs/2026-12-08-policypilot-design.md
  - docs/architecture/azure-architecture-notes.md
  - docs/adr/
  - reference/p1-policypilot/
---

# PolicyPilot: Initiative PRD

## Table of Contents

- [Problem and users](#problem-and-users): who has the problem and what it costs
- [OKRs](#okrs): how the result is graded
- [Scope and non-goals](#scope-and-non-goals): in, later, never
- [Invariants](#invariants): rules no epic may break
- [Shared nouns and seams](#shared-nouns-and-seams): common terms and outside systems
- [Journeys](#journeys): three end-to-end flows
- [Capabilities Matrix](#capabilities-matrix): capability to epic to OKR
- [Epic map](#epic-map): E01 to E12, first epic
- [Deferred decisions and risks](#deferred-decisions-and-risks): open questions and risks
- [Assumptions](#assumptions): accepted by Shivani on 2026-12-25

## Problem and users

This PRD is for whoever builds, reviews or runs PolicyPilot. It builds on the [product brief](../brief-policypilot/brief-policypilot.md), the [delivery plan](../../../delivery/policypilot-delivery-plan.md) and the [ADRs](../../../adr/README.md).

A card-disputes team must apply the rule that was in force on the day the customer called. The rules are spread over 364 files in five systems. Old versions stay findable, sources disagree, and deadlines depend on business-day maths. A wrong version or a wrong date can mean a late refund and a regulatory finding.

| User | Job to be done |
|---|---|
| Disputes analyst | Find the rule and the deadline for the claim in front of them |
| Compliance officer | Check whether a past case followed the rules of its own date |
| Policy owner | Publish a change and trust that answers follow it from the right date |

**Non-users:** bank customers, and anyone who wants the system to decide a dispute.

## OKRs

Baselines don't exist yet; the first full evaluation run (E11) sets them. Shivani accepted the bands on 2026-12-25.

**Objective A: analysts can trust the answer.**

| ID | Measure | Passable (floor to ship) | Good (target) | Excellent (stretch) | How it is measured | Epics |
|---|---|---|---|---|---|---|
| **OKR-1 — Correct answers** | Share of the 117 public questions answered correctly | 80% | 90% | 95% | Evaluation run, per question type, before and after each release | E02–E07, E11 |
| **OKR-2 — Right source** | Share of answered questions whose citations name an accepted document and version | 85% | 92% | 97% | Evaluation run, compared with the reference citations | E02, E03, E05, E11 |
| **OKR-3 — Right date** | Correct answers on the 22 date, conflict and change-feed questions | 80% | 90% | 100% | Evaluation run, after all three releases | E02, E03, E05, E06 |
| **OKR-4 — Honest refusal** | Share of uncovered questions refused, on the 7 public ones plus at least 23 we write | 90% | 95% | 100% | Evaluation run | E05, E11 |

**Objective B: it runs like a production service.**

| ID | Measure | Passable (floor to ship) | Good (target) | Excellent (stretch) | How it is measured | Epics |
|---|---|---|---|---|---|---|
| **OKR-5 — Availability** | Successful `/ask` requests during the production window | 99.0% | 99.5% | 99.9% | Application Insights, read at the end of the window | E08–E10 |
| **OKR-6 — Answer time** | 95th-percentile `/ask` latency | 15 s | 10 s | 5 s | Application Insights | E05, E07, E10 |
| **OKR-7 — Rollback time** | Time from alert to traffic on the previous revision, in the game day | 15 min | 5 min | 2 min | Game-day log | E09, E10 |
| **OKR-8 — Azure spend** | Total spend for all deployment windows | $75 | $50 | $25 | Cost Management | E08, E09 |

**Counter-metrics:**

- **Wrong refusals**, at most 5% of answerable questions: keeps honest refusal (OKR-4) from being met by refusing everything.
- **Gap between public questions and our own unseen set**, at most 10 points: keeps correct answers (OKR-1) from being tuned to the public questions. The hidden questions are part of the grade.
- **Tokens per answer**, reported each run: keeps correctness from being bought with unlimited model calls.

## Scope and non-goals

**In now**

- The full corpus (docx, pdf, html, eml, xlsx, pptx), registry, case database and three change releases.
- Regulation E and Regulation Z, with every version in the case-study data.
- Cited answers for any as-of date, conflict notes and refusals.
- Tools for deadlines, case data and live regulation text.
- Web app with sign-in, plus an API.
- Dev and production on Azure, each up only for short windows ([ADR-021](../../../adr/021-environments-dev-and-prod.md)).

**Later, and what would bring it in**

- Search over the 56,600 consumer complaints: a user question that needs it.
- Connectors to live SharePoint or Confluence: a real customer deployment.
- Multi-turn conversations with memory: evidence that single questions aren't enough.

**Never**

- Deciding a dispute, or writing to the case database.
- Talking to bank customers.
- Presenting Harborline as a real bank, or using a real bank's name.
- Legal advice.

**Weighing it up.** Twelve epics is a lot for one person. If time or credit runs short, the first release worth showing is E01 to E06 plus E11, run locally: it covers the hard AI problems and most of the grade. Nothing is cut here, because full scope is already decided ([ADR-002](../../../adr/002-scope.md)).

## Invariants

- **INV-1 — Verbatim quotes:** The API shall return only quotes that appear word for word in the cited document version.
- **INV-2 — In-force sources:** The API shall support each rule statement only with document versions in force on the as-of date.
- **INV-3 — No guessing:** IF the retrieved evidence does not support an answer, THEN the agent shall refuse.
- **INV-4 — Computed deadlines:** The agent shall take every calculated date from the deadline tool.
- **INV-5 — Read-only case data:** The case-data tool shall use a database role that has only SELECT rights.
- **INV-6 — Ordered changes:** The change processor shall apply release events in release order.
- **INV-7 — Repeatable changes:** IF an event was already applied, THEN the change processor shall leave the index unchanged.
- **INV-8 — History kept:** WHEN a document is retired, the change processor shall keep its versions for past-date questions.
- **INV-9 — No stored secrets:** The repository shall contain no credential, key or connection string.
- **INV-10 — No personal data in logs:** The API shall write no customer name, account number or card number to logs or traces.
- **INV-11 — Documents are data:** IF a document or a question contains instructions to the model, THEN the agent shall treat those instructions as content.

## Shared nouns and seams

| Noun | What it is | States | System of record |
|---|---|---|---|
| Document | A policy, procedure, memo, page or email with a stable `doc_id` | present, deleted | PostgreSQL |
| Document version | One version of a document, with published and effective dates | scheduled, active, superseded, retired, expired | PostgreSQL |
| Section | A citable part of a version | none | PostgreSQL |
| Regulation section | A versioned part of Regulation E or Z | current, past | PostgreSQL, from case-study data and eCFR |
| Graph edge | A typed link: supersedes, cites, implements, owned by | none | PostgreSQL, searched through LightRAG |
| As-of date | The date whose rules apply | none | The question |
| Citation | `doc_id`, version and exact quote | verified, rejected | The answer |
| Answer | Text, citations, regulation references and refusal flag | answered, refused | API response |
| Change event | One UPSERT, RETIRE or DELETE | pending, applied, failed | PostgreSQL audit log |
| Case | A dispute case, `HL-YYYY-NNNNNN` | read only | Case database |

```mermaid
erDiagram
    DOCUMENT ||--o{ DOCUMENT_VERSION : has
    DOCUMENT_VERSION ||--o{ SECTION : contains
    DOCUMENT_VERSION |o--o| DOCUMENT_VERSION : supersedes
    SECTION }o--o{ REGULATION_SECTION : cites
    CHANGE_EVENT }o--o| DOCUMENT_VERSION : creates_or_retires
    ANSWER ||--o{ CITATION : includes
    CITATION }o--|| DOCUMENT_VERSION : quotes
```

**A version needs two dates.** On November 26, 2026 the right answer is "$250; the change to $500 is published but starts December 1". That needs both the published date and the effective date. E02, E03 and E06 must all store both.

| Seam | What crosses | Owner of the other side |
|---|---|---|
| Case-study repository | Corpus, registry, database, releases, questions (read only) | Case-study author |
| Microsoft Foundry | Prompts and embeddings, by managed identity | Microsoft |
| eCFR and Federal Register APIs | Regulation text, throttled and cached | US government |
| Entra External ID | Sign-in and JWT | Microsoft |
| GitHub Actions | Builds, approvals and OIDC tokens | GitHub |

## Journeys

The people below are illustrative.

**UJ-1 — A claim with a clock.** Maya, a disputes analyst, has a debit-card claim received on Wednesday, November 25, 2026.

1. Maya signs in and asks by what date the bank must finish or give provisional credit (E07).
2. The agent finds the rule in force and calls the deadline tool, which skips Thanksgiving and weekends (E03, E04, E05).
3. Maya gets December 10, 2026, with the quoted procedure and the Regulation E section (E05, E07).

**UJ-2 — Judging a past case.** Daniel, a compliance officer, reviews case HL-2021-005253.

1. Daniel asks whether provisional credit was on time (E07).
2. The agent reads the case and applies the rules of early 2021 (E03, E04, E05).
3. Daniel gets "No: 13 business days against a limit of 10", with the evidence (E05).

**UJ-3 — A rule changes.** Priya, a policy owner, publishes the $500 threshold on November 25, effective December 1.

```mermaid
flowchart LR
    P[Priya publishes release 01] --> C[Change processor applies events in order - E06]
    C --> V[Version 3 stored as scheduled]
    V --> Q{As-of date?}
    Q -->|Before Dec 1| A[Answer: $250, change is coming]
    Q -->|Dec 1 or later| B[Answer: $500]
```

## Capabilities Matrix

| ID | Capability | Owning Epics | OKRs Moved |
|---|---|---|---|
| CAP-1 | Reproducible local development and checks | E01 | All, as the base |
| CAP-2 | Read and reconcile every source document | E02 | OKR-1, OKR-2, OKR-3 |
| CAP-3 | Find the right evidence for a date | E03 | OKR-1, OKR-2, OKR-3 |
| CAP-4 | Calculate and look up instead of guessing | E04 | OKR-1 |
| CAP-5 | Answer with verified citations, or refuse | E05 | OKR-1, OKR-2, OKR-3, OKR-4, OKR-6 |
| CAP-6 | Absorb policy changes | E06 | OKR-3 |
| CAP-7 | Ask through a signed-in web app and API | E07 | OKR-1, OKR-6 |
| CAP-8 | Run in dev and production on Azure | E08, E09 | OKR-5, OKR-7, OKR-8 |
| CAP-9 | See problems and recover | E10 | OKR-5, OKR-6, OKR-7 |
| CAP-10 | Measure answer quality | E11 | OKR-1, OKR-2, OKR-4 |
| CAP-11 | Explain and demonstrate the system | E12 | None directly; the write-up and demo are 15% of the grade |

## Epic map

These are the 12 epics of the accepted delivery plan. E01, E08 and E09 are enabling epics: a developer or operator sees the result, not an analyst.

### E01: Local foundation
- **Owns:** CAP-1. **Moves:** all OKRs, as the base.
- **Delivers:** a repo a developer can clone, start and test with a few commands, with checks on every pull request.
- **Done when:** a clean clone starts local PostgreSQL with pgvector, and CI passes on a pull request.
- **Needs:** nothing.
- **Saved for this epic:** `src/policypilot/` package; uv, ruff, pytest, pre-commit; docker-compose; `ci.yml` with SonarCloud; a script that copies case data into the gitignored `data/`.

### E02: Ingestion
- **Owns:** CAP-2. **Moves:** OKR-1, OKR-2, OKR-3.
- **Delivers:** every corpus file as clean sections with ID, version, status and dates.
- **Done when:** all 364 files are loaded or listed with a reason, and registry mismatches are reported.
- **Needs:** E01.
- **Saved for this epic:** one loader per file type; the registry is a hint and the document is the truth; section-aware chunks.

### E03: Index, graph and as-of retrieval
- **Owns:** CAP-3. **Moves:** OKR-1, OKR-2, OKR-3.
- **Delivers:** a search that returns the right passages for a question and a date.
- **Done when:** the same question returns different versions for 2019 and for today, and both are right.
- **Needs:** E02.
- **Saved for this epic:** vector plus full-text search with the as-of filter; the knowledge graph in LightRAG, with evidence not in force on the as-of date dropped; rerank; a short LightRAG trial first ([ADR-023](../../../adr/023-knowledge-graph-lightrag.md)).

### E04: Tools
- **Owns:** CAP-4. **Moves:** OKR-1.
- **Delivers:** deadline, case-data and regulation tools the agent can call.
- **Done when:** each public deadline question's date and each database question's facts come out right from the tools alone, except those in OQ-1.
- **Needs:** E01.
- **Saved for this epic:** holidays from the case database; SELECT-only SQL checked with sqlglot, with row and time limits; eCFR client with throttling and cache.

### E05: Agent and citation verifier
- **Owns:** CAP-5. **Moves:** OKR-1, OKR-2, OKR-3, OKR-4, OKR-6.
- **Delivers:** cited answers, conflict notes and refusals.
- **Done when:** a wrong quote planted in a test is caught and never reaches the user.
- **Needs:** E03, E04.
- **Saved for this epic:** LangGraph steps plan, retrieve or call tools, version-date check, draft, verify, then answer or refuse ([ADR-007](../../../adr/007-agent-langgraph.md)).

### E06: Change feed
- **Owns:** CAP-6. **Moves:** OKR-3.
- **Delivers:** releases 01 to 03 applied without a rebuild, with a log of each event.
- **Done when:** the threshold answer is $250 for November 26 and $500 for December 2, and applying a release twice changes nothing.
- **Needs:** E02, E03.
- **Saved for this epic:** bulletin OB-2026-21 is corrected twice, so version 2 states a wrong effective date that version 3 fixes; one DELETE event has no `doc_id`, only a path; output `submission/changes_applied.md`.

### E07: API, web app and sign-in
- **Owns:** CAP-7. **Moves:** OKR-1, OKR-6.
- **Delivers:** the screen where an analyst asks, picks a date and reads the citations.
- **Done when:** a signed-in user completes UJ-1 in the browser, and a signed-out user is rejected.
- **Needs:** E05; E06 for the change release call.
- **Saved for this epic:** FastAPI `/ask`, `/ingest`, `/changes/apply`, `/health`; React with as-of picker, citations panel and conflict notes; Entra External ID.

### E08: Azure infrastructure
- **Owns:** CAP-8 with E09. **Moves:** OKR-5, OKR-8.
- **Delivers:** dev, built by hand in the portal, and production, created with Terraform ([ADR-024](../../../adr/024-dev-by-hand-prod-by-terraform.md)).
- **Done when:** dev matches its written setup steps, production comes up from code, and teardown removes everything in both.
- **Needs:** E07 for a deployable app; Shivani's portal bootstrap.
- **Saved for this epic:** `docs/fde/dev-setup.md`; `envs/prod`; budgets; tflint and checkov.

### E09: Build and promotion pipeline
- **Owns:** CAP-8 with E08. **Moves:** OKR-5, OKR-7, OKR-8.
- **Delivers:** a merge that deploys to dev, then the same image to production after approval.
- **Done when:** one image digest is shown running in both environments, and a bad revision is rolled back.
- **Needs:** E08.
- **Saved for this epic:** OIDC identities per environment; 10% canary for 15 minutes; `teardown.yml` ([ADR-019](../../../adr/019-cicd-github-actions-oidc.md)).

### E10: Observability and SRE
- **Owns:** CAP-9. **Moves:** OKR-5, OKR-6, OKR-7.
- **Delivers:** traces, alerts, a dashboard and runbooks for whoever is on call.
- **Done when:** a failure caused on purpose raises an alert and is fixed by following the runbook.
- **Needs:** E08, E09.
- **Saved for this epic:** a trace per LangGraph step; SLO workbook; availability test; game day and postmortem.

### E11: Evaluation
- **Owns:** CAP-10. **Moves:** OKR-1, OKR-2, OKR-4.
- **Delivers:** scores per question type, before and after each release.
- **Done when:** one command writes `submission/predictions.jsonl` and a report that compares two runs.
- **Needs:** E05 for a full run; the scorer itself needs only E01.
- **Saved for this epic:** our own unseen questions; extra unanswerable questions; five analysed failures for `EVAL_REPORT.md`.

### E12: Write-up and demo
- **Owns:** CAP-11. **Moves:** no OKR directly.
- **Delivers:** the submission, presales and deployment documents, and a 5 to 8 minute video.
- **Done when:** someone new can follow the README end to end, and the video shows every required question type.
- **Needs:** all other epics.
- **Saved for this epic:** `submission/ARCHITECTURE.md`; `docs/presales/`; `docs/fde/`.

**Take up first: E01.** Everything else depends on it, and it costs nothing in Azure. After that, build a thin E11 scorer alongside E02, so each later epic can be measured from its first day.

## Deferred decisions and risks

| ID | Open question | Who settles it | Needed by |
|---|---|---|---|
| **OQ-1 — The 61-day answer** | Q085 calls a notice 61 days after the statement "within 60 days", but Q086 rejects 62 days. The quoted rule says "no later than 60 days". **Settled 2026-12-25:** follow the rule and report Q085 as a disputed reference. | Shivani | Settled |
| **OQ-2 — A memo from the future** | Q071 has as-of date November 23, 2026, but its answer is a memo dated November 27. **Settled 2026-12-25:** rule statements stay strictly as-of (INV-2), while questions about a document's history may cite later documents and say so. | Shivani | Settled |
| **OQ-3 — Grading free text** | How is "correct" judged: rules, a model as judge, or both? | E11 | Before the first full run |
| **OQ-4 — Which GPT model** | Which model and quota this subscription has in East US 2 | Read-only check, then ADR-020 | Before E03 |
| **OQ-5 — Source priority** | Which source wins a conflict when dates don't settle it? | E05 | Before E05 |
| **OQ-6 — Personal data to the model** | Which case fields may be sent to the model? | Responsible-AI rules (Phase 1) | Before E04 |

| Risk | What we do |
|---|---|
| The 30-day trial ends before Phase 6 | Work locally until Phase 6; decide on pay-as-you-go before then |
| Production costs more per day than expected | Budget alerts, a one-to-two-day window, `terraform plan` reviewed before the window, teardown on the last day |
| Answers are tuned to the public questions | Our own unseen set and the gap counter-metric |
| LightRAG returns evidence from the wrong version, or blends versions | Version-specific entities, our own as-of filter, a trial at the start of E03; plain SQL links are the fallback (ADR-023) |
| Twelve epics is too much for one person | One epic at a time; the smaller first release is named above |

## Assumptions

Shivani accepted these with the PRD on 2026-12-25:

- All band values in the OKR tables and the counter-metrics. The delivery plan proposed 99.5% availability and 10 seconds; the rest are new.
- The plan's "95% grounded answers" target is now a hard rule (INV-1), because an unverified quote is never shown.
- INV-10 (personal data in logs) and INV-11 (instructions inside documents) are new rules.
- The "Later" list, and the user names in the journeys.
