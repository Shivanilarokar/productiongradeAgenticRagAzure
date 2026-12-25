"""Database health check."""

from dataclasses import dataclass

import psycopg

from policypilot.settings import DatabaseSettings


class DatabaseError(Exception):
    """The database can't be used as it is."""


@dataclass(frozen=True)
class DatabaseStatus:
    postgres: str
    pgvector: str


def check_database(settings: DatabaseSettings) -> DatabaseStatus:
    try:
        with psycopg.connect(**settings.connect_args()) as conn:
            postgres = conn.execute("SHOW server_version").fetchone()
            pgvector = conn.execute(
                "SELECT extversion FROM pg_extension WHERE extname = 'vector'"
            ).fetchone()
    except psycopg.OperationalError as error:
        raise DatabaseError(
            f"Can't connect to PostgreSQL at {settings.host}:{settings.port}: {error}\n"
            "Start it with: docker compose up -d --wait\n"
            "If another database already uses this port, set POSTGRES_PORT in .env."
        ) from error
    if pgvector is None:
        raise DatabaseError("The pgvector extension is not installed in this database.")
    return DatabaseStatus(postgres=postgres[0], pgvector=pgvector[0])
