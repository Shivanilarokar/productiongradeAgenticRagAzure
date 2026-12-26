import psycopg

from policypilot import cli


def test_check_reports_an_unreachable_database(monkeypatch, capsys, tmp_path):
    def refuse(*args, **kwargs):
        raise psycopg.OperationalError("connection refused")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("POSTGRES_PASSWORD", "hunter2")
    monkeypatch.setattr("policypilot.database.psycopg.connect", refuse)

    assert cli.main(["check"]) == 1
    error = capsys.readouterr().err
    assert "docker compose up" in error
    assert "POSTGRES_PORT" in error
    assert "hunter2" not in error


def test_init_then_init_again(monkeypatch, capsys, tmp_path):
    monkeypatch.chdir(tmp_path)

    assert cli.main(["init"]) == 0
    first = (tmp_path / ".env").read_text()
    assert cli.main(["init"]) == 0
    assert (tmp_path / ".env").read_text() == first
    assert "already exists" in capsys.readouterr().out


def test_fetch_data_reports_a_bad_source(monkeypatch, capsys, tmp_path):
    monkeypatch.chdir(tmp_path)

    assert cli.main(["fetch-data", "--source", str(tmp_path)]) == 1
    assert "not a case-study folder" in capsys.readouterr().err
