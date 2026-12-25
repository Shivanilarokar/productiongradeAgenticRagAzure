# ADR-016: Retrieval and knowledge graph on Azure Database for PostgreSQL

- **Status:** Superseded by ADR-023
- **Date:** 2026-12-22

## Context
Answers must be date- and version-correct, the case database is relational, and a knowledge graph links documents, versions, sections, regulations, deadlines, roles and systems.

## Decision
One Azure Database for PostgreSQL flexible server (Burstable B1ms in dev) with VNet integration (delegated subnet and private DNS zone) holds three things:
1. **pgvector** (`vector` extension) chunks with doc_id, version, status, effective_from and effective_to columns.
2. **The knowledge graph in Apache AGE** (`age` extension, openCypher), built deterministically from metadata and regulation-citation extraction.
3. **The case database.**

Retrieval is hybrid (vector + full-text), then the as-of filter, then graph expansion. Both extensions must be allow-listed in `azure.extensions`; AGE also goes in `shared_preload_libraries`. Terraform sets both.

## Alternatives considered
Plain node and edge tables: still a valid fallback if AGE gets in the way. Cosmos DB for vectors plus a separate graph store: two databases and more idle cost. Azure AI Search: an extra service with its own fixed cost.

## Consequences
One database to operate and secure. As-of filtering is still a SQL predicate. Graph queries are Cypher, which is easy to explain in an interview. The server can be stopped between work sessions.
