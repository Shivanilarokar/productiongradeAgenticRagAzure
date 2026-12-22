# ADR-002: Scope: full build, no cuts

- **Status:** Accepted
- **Date:** 2026-12-08

## Context
There's an aggressive 2–3 day target, and a lot to build on both the AI side and the Azure platform side.

## Decision
Build everything: the full agentic RAG with knowledge graph and the full Azure platform, with dev and prod environments. Extend the timeline as needed.

## Alternatives considered
Simplify the AI (keep the full platform). Or trim the platform (keep the AI).

## Consequences
Takes longer. Cost is controlled by tearing environments down between deployment windows (ADR-021).
