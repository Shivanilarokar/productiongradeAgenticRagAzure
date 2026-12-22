# ADR-014: LLM provider: Microsoft Foundry

- **Status:** Superseded by ADR-020 (free trial has no Claude quota)
- **Date:** 2026-12-22

## Context
We need an LLM for planning and answering, plus an embedding model, with no API keys stored in the app.

## Decision
One Microsoft Foundry resource. It holds a Claude deployment (Messages API on the resource's `/anthropic` endpoint) for generation and an OpenAI `text-embedding-3-small` deployment for embeddings. The API and the ingest job authenticate with their **managed identity** (Entra ID token, `Cognitive Services User` role). Exact model versions, region availability and quota are verified at build time. A Claude deployment needs the Azure Marketplace terms accepted once in the Foundry portal.

## Alternatives considered
Azure OpenAI GPT models only: works, but we would lose Claude. Anthropic API direct: billed outside Azure and needs an API key.

## Consequences
Keyless calls and one resource to secure. Usage is billed to the subscription. Marketplace (partner) models may not be covered by free or promotional credits; check before deploying.
