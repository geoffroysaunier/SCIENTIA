import pytest

from scientia.acquisition.candidates import (
    SaveResult,
    list_candidates,
    mark_library_matches,
    normalize_doi,
    normalize_title,
    save_candidates,
)
from scientia.core.config import AppConfig
from scientia.core.database import connect
from scientia.core.permissions import (
    PermissionDenied,
    Permissions,
    create_permissions,
)
from scientia.web.openalex import Candidate

ALLOWED = create_permissions("acquisition:suggest")


def _candidate(**overrides):
    values = {
        "openalex_id": "https://openalex.org/W1",
        "title": "Engineering a Safer World",
        "authors": ("Nancy Leveson", "Autre Auteur"),
        "year": 2012,
        "work_type": "book",
        "doi": "https://doi.org/10.1/X",
        "citations": 3024,
        "oa_status": "hybrid",
        "license": None,
        "version": "publishedVersion",
        "pdf_url": None,
        "landing_url": "https://doi.org/10.1/x",
    }
    values.update(overrides)
    return Candidate(**values)


def _config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_normalize_title_ignores_case_accents_and_punctuation():
    assert normalize_title("L'Évolution  des Espèces !") == "l evolution des especes"


def test_normalize_doi_removes_prefix_and_case():
    assert normalize_doi("https://doi.org/10.1038/NATURE21707") == "10.1038/nature21707"
    assert normalize_doi("doi:10.1/x") == "10.1/x"
    assert normalize_doi(None) is None
    assert normalize_doi("  ") is None


def test_save_and_list_candidates(tmp_path):
    config = _config(tmp_path)
    second = _candidate(
        openalex_id="https://openalex.org/W2",
        title="Another Book",
        doi=None,
        year=None,
    )

    result = save_candidates([_candidate(), second], config, ALLOWED)
    stored = list_candidates(config=config)

    assert result == SaveResult(added=2, skipped=0)
    assert [item.title for item in stored] == ["Engineering a Safer World", "Another Book"]
    assert stored[0].doi == "10.1/x"
    assert stored[0].authors == "Nancy Leveson; Autre Auteur"
    assert stored[0].status == "suggéré"


def test_save_skips_same_openalex_id(tmp_path):
    config = _config(tmp_path)
    save_candidates([_candidate()], config, ALLOWED)

    result = save_candidates([_candidate()], config, ALLOWED)

    assert result == SaveResult(added=0, skipped=1)


def test_save_skips_same_doi_with_other_id(tmp_path):
    config = _config(tmp_path)
    save_candidates([_candidate()], config, ALLOWED)
    other = _candidate(
        openalex_id="https://openalex.org/W9",
        title="Different title",
        doi="https://doi.org/10.1/x",
    )

    result = save_candidates([other], config, ALLOWED)

    assert result.skipped == 1


def test_save_skips_same_title_and_year_without_doi(tmp_path):
    config = _config(tmp_path)
    save_candidates([_candidate(doi=None)], config, ALLOWED)
    other = _candidate(
        openalex_id="https://openalex.org/W9",
        title="engineering a SAFER world!",
        doi=None,
    )

    result = save_candidates([other], config, ALLOWED)

    assert result.skipped == 1


def test_save_requires_permission(tmp_path):
    with pytest.raises(PermissionDenied):
        save_candidates([_candidate()], _config(tmp_path), Permissions())


def test_list_filters_by_status(tmp_path):
    config = _config(tmp_path)
    save_candidates([_candidate()], config, ALLOWED)

    assert len(list_candidates("suggéré", config)) == 1
    assert list_candidates("refusé", config) == []
    with pytest.raises(ValueError):
        list_candidates("inconnu", config)

def test_mark_library_matches_flags_known_titles(tmp_path):
    config = _config(tmp_path)
    other = _candidate(
        openalex_id="https://openalex.org/W2",
        title="Other Book",
        doi=None,
        year=2000,
    )
    save_candidates([_candidate(), other], config, ALLOWED)
    connection = connect(config)
    connection.execute(
        "INSERT INTO documents (title, file_path, file_hash, file_type) "
        "VALUES (?, ?, ?, ?)",
        ("engineering a safer world", "/tmp/a.pdf", "hash1", "pdf"),
    )
    connection.commit()
    connection.close()

    assert mark_library_matches(config, ALLOWED) == 1
    known = list_candidates("déjà en bibliothèque", config)
    assert [item.title for item in known] == ["Engineering a Safer World"]
    assert [item.title for item in list_candidates("suggéré", config)] == ["Other Book"]
    assert mark_library_matches(config, ALLOWED) == 0


def test_mark_library_matches_requires_permission(tmp_path):
    with pytest.raises(PermissionDenied):
        mark_library_matches(_config(tmp_path), Permissions())
