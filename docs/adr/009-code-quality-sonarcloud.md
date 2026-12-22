# ADR-009: Code quality: SonarCloud

- **Status:** Accepted
- **Date:** 2026-12-08

## Context
We need static analysis, coverage tracking and a quality gate in CI without running a server.

## Decision
SonarCloud (free for public repositories), run from GitHub Actions (`ci.yml`, ADR-019). The pipeline fails if the quality gate fails. Self-hosted SonarQube on an Azure VM or container is documented as an alternative.

## Alternatives considered
Self-hosted SonarQube Community on Azure: an always-on instance plus a database.

## Consequences
Requires a public GitHub repository, or a paid plan for a private one.
