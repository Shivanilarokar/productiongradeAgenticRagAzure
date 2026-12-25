import psycopg
import pytest

from policypilot.database import check_database
from policypilot.settings import DatabaseSettings

pytestmark = pytest.mark.integration


def test_database_has_pgvector():
    status = check_database(DatabaseSettings.load())

    assert status.postgres.startswith("16.")
    assert status.pgvector == "0.8.2"


def test_vector_search_returns_the_nearest_row():
    settings = DatabaseSettings.load()
    with psycopg.connect(**settings.connect_args()) as conn:
        conn.execute("CREATE TEMP TABLE t (name text, v vector(2))")
        conn.execute("INSERT INTO t VALUES ('near', '[1,0]'), ('far', '[0,1]')")
        row = conn.execute("SELECT name FROM t ORDER BY v <=> '[0.9,0.1]' LIMIT 1").fetchone()

    assert row == ("near",)
