# ADR-007: Agent framework: LangGraph

- **Status:** Accepted
- **Date:** 2026-12-08

## Context
The agent loop must plan, retrieve, call tools, verify versions and dates, verify citations, and refuse when evidence is missing.

## Decision
A LangGraph StateGraph calls an Azure OpenAI GPT model in Microsoft Foundry (ADR-020):
- **Model access:** the LangChain Azure OpenAI chat integration, with the exact class checked with Context7 when the code is written.
- **Auth:** `DefaultAzureCredential`, which uses the managed identity in Azure and your `az login` locally.
- **Nodes:** plan → retrieve/tools → version-date check → draft → citation verifier → answer or refuse.

## Alternatives considered
Microsoft Agent Framework. Foundry Agent Service (managed).

## Consequences
Each node can be unit-tested, and checkpointing gives conversation state.
