import pytest

from policypilot import case_data
from policypilot.case_data import CaseDataError, copy_case_data


@pytest.fixture
def source(tmp_path, monkeypatch):
    monkeypatch.setattr(case_data, "EXPECTED_CORPUS_FILES", 2)
    monkeypatch.setattr(case_data, "EXPECTED_QUESTIONS", 1)
    root = tmp_path / "source"
    for name in ("data/corpus/wiki/a.html", "data/corpus/email/b.eml", "changes/r1/events.jsonl"):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name)
    (root / "eval").mkdir()
    (root / "eval/questions_public.jsonl").write_text('{"id": "Q001"}\n')
    return root


def test_copies_everything_and_leaves_the_source_alone(source, tmp_path):
    before = sorted(p.relative_to(source) for p in source.rglob("*"))

    summary = copy_case_data(source, tmp_path / "out")

    assert (summary.corpus_files, summary.questions) == (2, 1)
    assert (tmp_path / "out/data/corpus/wiki/a.html").read_text() == "data/corpus/wiki/a.html"
    assert (tmp_path / "out/changes/r1/events.jsonl").exists()
    assert sorted(p.relative_to(source) for p in source.rglob("*")) == before


def test_can_run_twice(source, tmp_path):
    copy_case_data(source, tmp_path / "out")

    assert copy_case_data(source, tmp_path / "out").corpus_files == 2


def test_missing_corpus_file_is_an_error(source, tmp_path):
    (source / "data/corpus/wiki/a.html").unlink()

    with pytest.raises(CaseDataError, match="1 corpus files, expected 2"):
        copy_case_data(source, tmp_path / "out")


def test_wrong_folder_is_an_error(tmp_path):
    with pytest.raises(CaseDataError, match="not a case-study folder"):
        copy_case_data(tmp_path, tmp_path / "out")
