"""Copy the case-study data into the gitignored data/ folder."""

import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

REPOSITORY = "https://github.com/fnusatvik07/p1-policypilot.git"
COMMIT = "799585d2cd0dd240c52252346fb61a0a59f85c59"
LOCAL_SOURCE = Path("reference/p1-policypilot")
DESTINATION = Path("data/case-study")
FOLDERS = ("data", "changes", "eval")
EXPECTED_CORPUS_FILES = 364
EXPECTED_QUESTIONS = 117


class CaseDataError(Exception):
    """The case-study data is missing or incomplete."""


@dataclass(frozen=True)
class CaseDataSummary:
    corpus_files: int
    questions: int


def copy_case_data(source: Path, destination: Path) -> CaseDataSummary:
    if not all((source / folder).is_dir() for folder in FOLDERS):
        raise CaseDataError(f"{source} is not a case-study folder")
    for folder in FOLDERS:
        shutil.copytree(source / folder, destination / folder, dirs_exist_ok=True)
    return verify_case_data(destination)


def verify_case_data(root: Path) -> CaseDataSummary:
    files = sum(1 for path in (root / "data/corpus").rglob("*") if path.is_file())
    questions_file = root / "eval/questions_public.jsonl"
    questions = 0
    if questions_file.is_file():
        lines = questions_file.read_text(encoding="utf-8").splitlines()
        questions = sum(1 for line in lines if line.strip())
    if files != EXPECTED_CORPUS_FILES:
        raise CaseDataError(f"Found {files} corpus files, expected {EXPECTED_CORPUS_FILES}")
    if questions != EXPECTED_QUESTIONS:
        raise CaseDataError(f"Found {questions} questions, expected {EXPECTED_QUESTIONS}")
    return CaseDataSummary(corpus_files=files, questions=questions)


def fetch_case_data(source: Path | None = None, destination: Path = DESTINATION) -> CaseDataSummary:
    """Copy from a local folder, or download the pinned commit when there is none."""
    if source is None and LOCAL_SOURCE.is_dir():
        source = LOCAL_SOURCE
    if source is not None:
        return copy_case_data(source, destination)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        _download(Path(folder))
        return copy_case_data(Path(folder), destination)


def _download(folder: Path) -> None:
    git = shutil.which("git")
    if git is None:
        raise CaseDataError("Git is not installed")
    for args in (
        ["init", "--quiet"],
        ["fetch", "--quiet", "--depth", "1", REPOSITORY, COMMIT],
        ["-c", "core.longpaths=true", "checkout", "--quiet", "FETCH_HEAD"],
    ):
        # Fixed arguments, no shell and no user input.
        result = subprocess.run([git, "-C", str(folder), *args], check=False)  # noqa: S603
        if result.returncode != 0:
            raise CaseDataError(f"Couldn't download the case-study data (git {args[0]} failed)")
