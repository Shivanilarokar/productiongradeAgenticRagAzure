import pytest

from policypilot.settings import DatabaseSettings, SettingsError, write_env_file


def test_init_writes_a_random_password(tmp_path):
    first, second = tmp_path / "a.env", tmp_path / "b.env"

    assert write_env_file(first) is True
    assert write_env_file(second) is True

    assert first.read_text() != second.read_text()
    assert len(DatabaseSettings.load(first, environ={}).password) >= 32


def test_init_keeps_an_existing_file(tmp_path):
    env = tmp_path / ".env"
    env.write_text("POSTGRES_PASSWORD=mine\n")

    assert write_env_file(env) is False
    assert env.read_text() == "POSTGRES_PASSWORD=mine\n"


def test_environment_wins_over_the_file(tmp_path):
    env = tmp_path / ".env"
    env.write_text("POSTGRES_PASSWORD=file\nPOSTGRES_PORT=5440\n")

    settings = DatabaseSettings.load(env, environ={"POSTGRES_PASSWORD": "environment"})

    assert settings.password == "environment"
    assert settings.port == 5440


def test_missing_password_names_the_fix(tmp_path):
    with pytest.raises(SettingsError, match="policypilot init"):
        DatabaseSettings.load(tmp_path / "missing.env", environ={})


def test_bad_port_is_rejected(tmp_path):
    with pytest.raises(SettingsError, match="POSTGRES_PORT"):
        DatabaseSettings.load(
            tmp_path / "missing.env",
            environ={"POSTGRES_PASSWORD": "x", "POSTGRES_PORT": "abc"},
        )


def test_password_is_hidden_when_printed(tmp_path):
    settings = DatabaseSettings.load(tmp_path / "x", environ={"POSTGRES_PASSWORD": "hunter2"})

    assert "hunter2" not in repr(settings)
