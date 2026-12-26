# ADR-022: Evaluation: a Container Apps job as the release gate

- **Status:** Accepted
- **Date:** 2026-12-25
- **Amends:** ADR-019 (adds the evaluation steps to `deploy.yml`)

## Context
The plan had a 20-question evaluation step before traffic moves, but didn't say where it runs. The database is private, so GitHub-hosted runners can't reach it. Azure Monitor stores and shows scores; it doesn't run our evaluation.

## Decision
A manually triggered **Container Apps job, `eval`**, runs in the same environment as the API. It uses the **same image** (same git SHA) with a different start command, and calls the agent code directly. It has its own managed identity. GitHub Actions starts it and waits for the result.

| When | What runs | If it fails |
|---|---|---|
| Pull request | Unit tests for the scoring code, no model calls | The PR check fails |
| Deploy to dev | Smoke test, then the `eval` job with 20 questions | The new revision gets no traffic |
| Before and after each change release, and on dev before a prod promotion | The `eval` job with all 117 questions | The reviewer doesn't approve prod |
| Live | Every answer's quotes are checked against the cited text | An Azure Monitor alert |

- **Scores:** correctness by question type, citation, date and version, and refusal.
- **Results:** full reports go to a Blob Storage container; summary scores go to Application Insights.
- **Still open:** how free-text answers are judged (PRD OQ-3) and the pass thresholds (Phase 1 eval strategy).

## Alternatives considered
Running it on the GitHub runner: it can't reach the private database. Running it only through the public API: it needs a signed-in test user and tests the network path as well as the answers; the smoke test already covers that path. Microsoft Foundry's evaluation service: it doesn't know our as-of date and exact-quote rules, so we'd still write our own scorers.

## Consequences
One more job to deploy, but no new image. Every run uses model tokens, so the full set runs only at the points above. Because the job calls the agent directly, the smoke test must still cover sign-in and HTTP.
