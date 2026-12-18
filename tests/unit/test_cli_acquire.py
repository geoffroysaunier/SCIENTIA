import pytest

from scientia.acquisition.candidates import save_candidates
from scientia.cli.main import main
from scientia.core.config import AppConfig
from scientia.core.permissions import create_permissions
from scientia.web.openalex import Candidate


def _candidate(**overrides):
    values = {
        "openalex_id": "https://openalex.org/W1",
        "title": "Engineering a Safer World",
        "authors": ("Nancy Leveson",),
        "year": 2012,
        "work_type": "book",
        "doi": "https://doi.org/10.1/x",
        "citations": 3024,
        "oa_status": "hybrid",
        "license": None,
        "version": "publishedVersion",
        "pdf_url": None,
        "landing_url": "https://doi.org/10.1/x",
    }
    values.update(overrides)
    return Candidate(**values)


def _save(tmp_path):
    save_candidates(
        [_candidate()],
        AppConfig(data_dir=tmp_path),
        create_permissions("acquisition:suggest"),
    )


def test_acquire_list_prints_saved_candidates(tmp_path, capsys):
    _save(tmp_path)

    code = main(["--data-dir", str(tmp_path), "acquire", "list"])

    out = capsys.readouterr().out
    assert code == 0
    assert "[suggéré] Engineering a Safer World (2012) - Nancy Leveson" in out
    assert "3024 citations" in out
    assert "DOI : 10.1/x" in out
    assert "Page : https://doi.org/10.1/x (pas de PDF direct)" in out


def test_acquire_list_filters_by_status(tmp_path, capsys):
    _save(tmp_path)

    code = main(["--data-dir", str(tmp_path), "acquire", "list", "--status", "refusé"])

    captured = capsys.readouterr()
    assert code == 0
    assert "Engineering" not in captured.out
    assert "Aucune suggestion" in captured.err


def test_acquire_list_reports_empty_list(tmp_path, capsys):
    code = main(["--data-dir", str(tmp_path), "acquire", "list"])

    assert code == 0
    assert "Aucune suggestion" in capsys.readouterr().err


def test_acquire_list_rejects_unknown_status(tmp_path):
    with pytest.raises(SystemExit):
        main(["--data-dir", str(tmp_path), "acquire", "list", "--status", "inconnu"])


def test_acquire_without_subcommand_shows_help(tmp_path):
    with pytest.raises(SystemExit):
        main(["--data-dir", str(tmp_path), "acquire"])

def test_acquire_missing_lists_suggestions(tmp_path, capsys):
    _save(tmp_path)

    code = main(["--data-dir", str(tmp_path), "acquire", "missing"])

    assert code == 0
    assert "Engineering a Safer World" in capsys.readouterr().out


def test_acquire_missing_reports_empty_list(tmp_path, capsys):
    code = main(["--data-dir", str(tmp_path), "acquire", "missing"])

    assert code == 0
    assert "Rien à acquérir" in capsys.readouterr().err
