# PolicyPilot

An assistant for bank card-dispute teams. It answers US Regulation E and Regulation Z questions with exact, version-correct citations, for any date, and says so when the documents don't cover a question.

**Status:** local foundation. The assistant itself isn't built yet; see the [delivery plan](docs/delivery/policypilot-delivery-plan.md).

## Run it locally

You need [uv](https://docs.astral.sh/uv/), Git and Docker (running).

```
uv sync                          # install Python packages
uv run policypilot init          # create .env with a random database password
docker compose up -d --wait      # start PostgreSQL with pgvector
uv run policypilot check         # confirm the database is ready
uv run policypilot fetch-data    # copy the case-study data into data/ (about 250 MB)
uv run pytest                    # run every test
```

The database listens on port 5434, on your machine only. If that port is taken, add `POSTGRES_PORT=<free port>` to `.env`.

Optional: `uv run pre-commit install` runs the lint checks before each commit. `docker compose down` stops the database and keeps its data.

Harborline Bank is a fictional case-study bank.
