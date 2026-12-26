---
type: epic
title: "Local foundation"
parent: initiative-policypilot
covers: [CAP-1]
okrs: []
invariants: [INV-9]
sources:
  - docs/product/initiative-policypilot/prd-policypilot/prd-policypilot.md
companions: []
after: []
refined: true
risk: low
---

# Local foundation

## Description

E01 of the PRD: the base every other epic builds on. It costs nothing in Azure.

## Outcome

A developer can clone, start and test PolicyPilot with a few commands, and every pull request is checked.

## Invariants

- **INV-9 — No stored secrets:** The repository shall contain no credential, key or connection string.

## Requirements

- **E01-REQ-01 — Local settings:** WHEN a developer runs `policypilot init`, the CLI shall write a `.env` file with a random database password.
- **E01-REQ-02 — Settings kept:** IF `.env` already exists, THEN the CLI shall leave it unchanged.
- **E01-REQ-03 — Local database:** WHEN a developer runs `docker compose up`, Compose shall start PostgreSQL on the local machine only.
- **E01-REQ-04 — Health check:** WHEN a developer runs `policypilot check`, the CLI shall report the PostgreSQL and pgvector versions.
- **E01-REQ-05 — Unreachable database:** IF the database is unreachable, THEN `policypilot check` shall exit with an error that names the fix.
- **E01-REQ-06 — Case data:** WHEN a developer runs `policypilot fetch-data`, the CLI shall copy the case-study data into the gitignored `data/` folder.
- **E01-REQ-07 — Incomplete data:** IF the copied data lacks 364 corpus files or 117 questions, THEN the CLI shall exit with an error.
- **E01-REQ-08 — Pull request checks:** WHEN a pull request is opened or updated, GitHub Actions shall run lint, format, unit and database checks.
- **E01-REQ-09 — Failed checks shown:** IF a check fails, THEN GitHub Actions shall mark the pull request as failed.
- **E01-REQ-10 — Quality gate:** WHEN a pull request is updated, SonarCloud shall report its quality gate on the pull request.

## Story Coverage Matrix

| Story | Slice | Requirements Covered | Binding Invariants | OKRs Moved |
| --- | --- | --- | --- | --- |
| **S1** | A developer runs PolicyPilot locally | E01-REQ-01 to E01-REQ-07 | INV-9 | none |
| **S2** | Every pull request is checked | E01-REQ-08 to E01-REQ-10 | INV-9 | none |

## Done when

- A clean clone starts local PostgreSQL with pgvector by following the README.
- CI passes on a pull request.
- SonarCloud reports on a pull request.

## Boundaries

- Non-goal: reading the corpus; owner: E02.
- Non-goal: Terraform checks in CI; owner: E08.

## References

- parent — docs/product/initiative-policypilot/prd-policypilot/prd-policypilot.md, section E01

## Notes

- Decision: 2026-12-25, two stories: the local journey and the pull request journey can be checked separately.
