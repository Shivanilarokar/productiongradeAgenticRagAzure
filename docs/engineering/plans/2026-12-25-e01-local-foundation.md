# E01 build plan: local foundation

**Goal:** a developer can clone, start and test the repo with a few commands, and every pull request is checked. Requirements are in the [E01 ticket](../../product/initiative-policypilot/tickets/epic-local-foundation/epic-local-foundation.md).

**Tools:** Python 3.11, uv, ruff, pytest, psycopg 3, Docker Compose with `pgvector/pgvector:0.8.2-pg16`, GitHub Actions.

| Step | Files | Proven by |
|---|---|---|
| 1. Local settings with a random password | `src/policypilot/settings.py` | `tests/unit/test_settings.py` |
| 2. Local PostgreSQL and a health check | `compose.yaml`, `docker/postgres/`, `src/policypilot/database.py` | `tests/integration/test_database.py` |
| 3. Case-study data copied and counted | `src/policypilot/case_data.py` | `tests/unit/test_case_data.py`, and one real run |
| 4. Commands: `init`, `check`, `fetch-data` | `src/policypilot/cli.py` | `tests/unit/test_cli.py` |
| 5. Checks on every pull request | `.github/workflows/ci.yml` | a green run on the E01 pull request |
| 6. SonarCloud quality gate | `ci.yml`, `sonar-project.properties` | a report on a pull request |

Step 6 needs Shivani to connect the repository in SonarCloud first.

**Choices:**
- The database password is generated into the gitignored `.env`, so none is committed.
- The database listens only on the local machine, on port 5434, to avoid other local PostgreSQL servers.
- The case-study download is pinned to one commit, and file counts are checked after copying.
- GitHub Actions are pinned to full commit hashes.
- To check in E08: which PostgreSQL and pgvector versions Azure offers, so local matches.
