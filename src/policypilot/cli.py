"""Developer commands: policypilot init, check and fetch-data."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from policypilot.case_data import DESTINATION, CaseDataError, fetch_case_data
from policypilot.database import DatabaseError, check_database
from policypilot.settings import DatabaseSettings, SettingsError, write_env_file


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="policypilot")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="create .env with a random local database password")
    commands.add_parser("check", help="check the local database")
    fetch = commands.add_parser("fetch-data", help="copy the case-study data into data/")
    fetch.add_argument("--source", type=Path, help="a local copy of the case-study repository")
    args = parser.parse_args(argv)

    try:
        if args.command == "init":
            created = write_env_file()
            print("Created .env" if created else ".env already exists; left unchanged")
        elif args.command == "check":
            status = check_database(DatabaseSettings.load())
            print(f"PostgreSQL {status.postgres}, pgvector {status.pgvector}: ready")
        else:
            summary = fetch_case_data(args.source)
            print(
                f"{summary.corpus_files} corpus files and {summary.questions} questions "
                f"in {DESTINATION.as_posix()}"
            )
    except (SettingsError, DatabaseError, CaseDataError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


def entrypoint() -> None:
    sys.exit(main())
