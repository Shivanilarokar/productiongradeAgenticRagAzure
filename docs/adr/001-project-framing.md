# ADR-001: Project framing

- **Status:** Accepted
- **Date:** 2026-12-08

## Context
The project is a resume and interview showcase. It's built on the PolicyPilot case-study corpus: 364 synthetic bank documents, a case database, and real US Reg E/Z data.

## Decision
Present it as a production-grade compliance assistant for a bank's card-disputes team, built on a realistic bank corpus. Use no real-bank branding.

## Alternatives considered
Rebranding as a real bank (for example HDFC). Rejected because it would fabricate a real organization's records, and the content is US-regulation (Reg E/Z, CFPB), not RBI.

## Consequences
Every claim made in interviews is backed by real engineering that was actually built.
