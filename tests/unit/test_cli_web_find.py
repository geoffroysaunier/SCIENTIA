from scientia.acquisition.candidates import list_candidates
from scientia.cli import main as cli
from scientia.cli.main import main, requests_online
from scientia.core.config import AppConfig
from scientia.web.openalex import Candidate, OpenAlexError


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
        "license": "cc-by-nc-nd",
        "version": "publishedVersion",
        "pdf_url": None,
        "landing_url": "https://doi.org/10.1/x",
    }
    values.update(overrides)
    return Candidate(**values)


def test_web_find_prints_candidates(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "search_works", lambda *a, **k: [_candidate()])

    code = main(["--data-dir", str(tmp_path), "web", "find", "safety", "--online"])

    out = capsys.readouterr().out
    assert code == 0
    assert "Engineering a Safer World (2012) - Nancy Leveson" in out
    assert "3024 citations" in out
    assert "cc-by-nc-nd" in out
    assert "Page : https://doi.org/10.1/x (pas de PDF direct)" in out


def test_web_find_passes_options(tmp_path, monkeypatch):
    seen = {}

    def fake(query, *args, **kwargs):
        seen["query"] = query
        seen.update(kwargs)
        return []

    monkeypatch.setattr(cli, "search_works", fake)

    main(
        [
            "--data-dir", str(tmp_path),
            "web", "find", "safety", "--online",
            "--type", "book", "--limit", "3", "--include-closed","--sort", "relevance",
        ]
    )

    assert seen["query"] == "safety"
    assert seen["work_type"] == "book"
    assert seen["limit"] == 3
    assert seen["open_access_only"] is False
    assert seen["sort"] == "relevance"

def test_web_find_reports_no_result(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "search_works", lambda *a, **k: [])

    code = main(["--data-dir", str(tmp_path), "web", "find", "x", "--online"])

    assert code == 0
    assert "Aucun résultat" in capsys.readouterr().err


def test_web_find_reports_errors(tmp_path, monkeypatch, capsys):
    def failing(*args, **kwargs):
        raise OpenAlexError("Réponse OpenAlex illisible")

    monkeypatch.setattr(cli, "search_works", failing)

    code = main(["--data-dir", str(tmp_path), "web", "find", "x", "--online"])

    assert code == 1
    assert "illisible" in capsys.readouterr().err


def test_web_find_is_offline_by_default(tmp_path, capsys):
    code = main(["--data-dir", str(tmp_path), "web", "find", "x"])

    assert code == 1
    assert capsys.readouterr().err.startswith("Erreur")


def test_requests_online_for_web_find():
    assert requests_online(["web", "find", "x", "--online"]) is True
    assert requests_online(["web", "find", "x"]) is False

def test_web_find_prints_pdf_link_when_available(tmp_path, monkeypatch, capsys):
    candidate = _candidate(pdf_url="https://example.org/a.pdf")
    monkeypatch.setattr(cli, "search_works", lambda *a, **k: [candidate])

    main(["--data-dir", str(tmp_path), "web", "find", "safety", "--online"])

    out = capsys.readouterr().out
    assert "PDF : https://example.org/a.pdf" in out
    assert "Page :" not in out


def test_web_find_reports_missing_links(tmp_path, monkeypatch, capsys):
    candidate = _candidate(landing_url=None)
    monkeypatch.setattr(cli, "search_works", lambda *a, **k: [candidate])

    main(["--data-dir", str(tmp_path), "web", "find", "safety", "--online"])

    assert "Page : aucun lien (pas de PDF direct)" in capsys.readouterr().out

def test_web_find_marks_truncated_authors(tmp_path, monkeypatch, capsys):
    candidate = _candidate(author_count=9)
    monkeypatch.setattr(cli, "search_works", lambda *a, **k: [candidate])

    main(["--data-dir", str(tmp_path), "web", "find", "safety", "--online"])

    assert "Nancy Leveson et al." in capsys.readouterr().out

def test_web_find_save_stores_candidates(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "search_works", lambda *a, **k: [_candidate()])

    code = main(
        ["--data-dir", str(tmp_path), "web", "find", "safety", "--online", "--save"]
    )

    stored = list_candidates(config=AppConfig(data_dir=tmp_path))
    assert code == 0
    assert "1 ajoutée(s), 0 déjà connue(s)" in capsys.readouterr().out
    assert [item.title for item in stored] == ["Engineering a Safer World"]


def test_web_find_save_twice_reports_known(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "search_works", lambda *a, **k: [_candidate()])
    args = ["--data-dir", str(tmp_path), "web", "find", "safety", "--online", "--save"]
    main(args)
    capsys.readouterr()

    main(args)

    assert "0 ajoutée(s), 1 déjà connue(s)" in capsys.readouterr().out


def test_web_find_without_save_stores_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "search_works", lambda *a, **k: [_candidate()])

    main(["--data-dir", str(tmp_path), "web", "find", "safety", "--online"])

    assert list_candidates(config=AppConfig(data_dir=tmp_path)) == []

def test_web_find_save_classifies_open_candidates(tmp_path, monkeypatch):
    candidate = _candidate(pdf_url="https://example.org/a.pdf")
    monkeypatch.setattr(cli, "search_works", lambda *a, **k: [candidate])

    main(["--data-dir", str(tmp_path), "web", "find", "safety", "--online", "--save"])

    stored = list_candidates(config=AppConfig(data_dir=tmp_path))
    assert [item.status for item in stored] == ["ouvert disponible"]
