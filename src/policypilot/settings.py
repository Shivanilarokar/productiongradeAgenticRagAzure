"""Local settings, read from the environment and an uncommitted .env file."""

import os
import secrets
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values

ENV_FILE = Path(".env")


class SettingsError(Exception):
    """A setting is missing or invalid."""


@dataclass(frozen=True)
class DatabaseSettings:
    password: str = field(repr=False)
    host: str = "127.0.0.1"
    port: int = 5434
    user: str = "policypilot"
    dbname: str = "policypilot"

    @classmethod
    def load(
        cls, env_file: Path = ENV_FILE, environ: Mapping[str, str] | None = None
    ) -> "DatabaseSettings":
        values = {**dotenv_values(env_file), **(os.environ if environ is None else environ)}
        password = values.get("POSTGRES_PASSWORD")
        if not password:
            raise SettingsError("POSTGRES_PASSWORD is not set. Run: uv run policypilot init")
        port = values.get("POSTGRES_PORT") or str(cls.port)
        if not port.isdecimal():
            raise SettingsError(f"POSTGRES_PORT must be a number, not {port!r}")
        return cls(
            password=password,
            host=values.get("POSTGRES_HOST") or cls.host,
            port=int(port),
            user=values.get("POSTGRES_USER") or cls.user,
            dbname=values.get("POSTGRES_DB") or cls.dbname,
        )

    def connect_args(self) -> dict[str, str | int]:
        return {
            "host": self.host,
            "port": self.port,
            "user": self.user,
            "password": self.password,
            "dbname": self.dbname,
            "connect_timeout": 5,
        }


def write_env_file(path: Path = ENV_FILE) -> bool:
    """Create the file with a random password. Return False if it already exists."""
    try:
        with path.open("x", encoding="utf-8", newline="\n") as file:
            file.write(f"POSTGRES_PASSWORD={secrets.token_urlsafe(32)}\n")
    except FileExistsError:
        return False
    return True
