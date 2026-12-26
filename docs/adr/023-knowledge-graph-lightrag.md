# ADR-023: Knowledge graph and retrieval: LightRAG on PostgreSQL

- **Status:** Accepted
- **Date:** 2026-12-25
- **Supersedes:** ADR-016

## Context
The case study asks for a knowledge graph and calls LightRAG "a good starting point", while allowing any stack. The project owner chose LightRAG.

LightRAG (`lightrag-hku`, MIT licence) is a Python library. It stores text chunks, entities and relationships, and searches them by vector and by graph. We checked release 1.5.8 and found:
- It can keep all its data in PostgreSQL. Its Apache AGE storage (`PGGraphStorage`) is deprecated; the replacement, `PGTableGraphStorage`, uses ordinary tables and needs no extension.
- Its query options have **no date, version or document filter**.
- Its automatic extraction merges facts about the same entity across documents, so a $250 rule and the $500 rule that replaces it could be blended.
- Its model functions are pluggable, but its own Azure OpenAI helpers expect an API key. Its PostgreSQL connection needs a password.

## Decision
One Azure Database for PostgreSQL flexible server (Burstable B1ms in dev, VNet-integrated) holds:
1. **Our tables:** documents, versions, published and effective dates, sections, and the case database. These are the source of truth.
2. **LightRAG's tables:** `PGKVStorage`, `PGVectorStorage`, `PGTableGraphStorage` and `PGDocStatusStorage`. **pgvector** is the only extension; Apache AGE is dropped.

How we use LightRAG:
- **Build:** we insert our own graph (`insert_custom_kg`) from document metadata and extracted regulation citations. Version-specific entity names include the version, so versions never merge. LightRAG's LLM extraction starts switched off; we turn it on only if an evaluation run shows it helps.
- **Search:** we call `aquery_data`, which returns evidence without writing an answer. Our own SQL search (vector and full-text, filtered by the as-of date) runs beside it. Anything from LightRAG that isn't in force on the as-of date is dropped before the agent sees it.
- **Answer:** LangGraph still plans, checks dates, drafts and verifies quotes (ADR-007). LightRAG never writes the final answer.
- **Access:** we pass our own model functions, which use the managed identity. The database password lives in Key Vault.
- **Version:** pinned to 1.5.8; upgrades go through a full evaluation run.

E03 starts with a short trial on a few documents that have several versions. It must show correct answers for two dates, and that applying, retiring and deleting a document leaves no stale evidence.

## Alternatives considered
Apache AGE with our own Cypher (ADR-016): more code to write, and an extra extension. LightRAG end to end, including its answers: simplest, but it can't guarantee the right version or exact quotes. Microsoft GraphRAG and Neo4j: not evaluated.

## Consequences
We use the recommended framework and still control dates and citations. Local setup is simpler because the standard pgvector image is enough. We now depend on a fast-moving library, and there is one database password to store and rotate. If the trial fails, our own tables still hold every link, so plain SQL is the fallback.
