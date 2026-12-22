# ADR-020: LLM provider: Azure OpenAI GPT in Microsoft Foundry

- **Status:** Accepted
- **Date:** 2026-12-22
- **Supersedes:** ADR-014

## Context
The Azure subscription is a free trial. Microsoft Learn says free-trial, student and credit-only subscriptions aren't supported for Claude in Foundry: their Claude quota is 0, and Claude usage is billed to a card, not to credit. The project owner chose GPT only.

## Decision
One Microsoft Foundry resource with two Azure OpenAI deployments:
- a GPT chat model for planning, drafting and citation repair;
- `text-embedding-3-small` for embeddings.

Callers authenticate with a **managed identity** (Entra ID token, `Cognitive Services OpenAI User` role), so no API keys. The exact GPT model, version and quota available to this subscription in East US 2 are checked read-only in Phase 0 and pinned in Terraform.

## Alternatives considered
Claude on Foundry: needs a pay-as-you-go subscription. Pluggable providers with GPT first: more code paths to test, and not needed for the showcase.

## Consequences
All model usage is paid from the trial credit. The agent code talks to one provider. Prompt and eval thresholds are tuned for the chosen GPT model.
