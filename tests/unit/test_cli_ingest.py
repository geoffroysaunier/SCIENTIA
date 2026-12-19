from scientia.cli import main as cli
from scientia.cli.main import main
from scientia.ingest.queue import QueueItem


def _item(status="validé"):
    return QueueItem(id=1, document_id=4, status=status, created_at="2026-12-19")


def test_ingest_list_prints_items(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "list_queue", lambda *a, **k: [_item("en attente")])

    code = main(["--data-dir", str(tmp_path), "ingest", "list"])

    assert code == 0
    assert "1. [en attente] document 4" in capsys.readouterr().out


def test_ingest_list_reports_empty_queue(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "list_queue", lambda *a, **k: [])

    code = main(["--data-dir", str(tmp_path), "ingest", "list"])

    assert code == 0
    assert "vide" in capsys.readouterr().out


def test_ingest_validate_prints_new_status(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "validate_queue_item", lambda *a, **k: _item())

    code = main(["--data-dir", str(tmp_path), "ingest", "validate", "1", "validé"])

    assert code == 0
    assert "Élément 1 : validé" in capsys.readouterr().out


def test_ingest_validate_reports_error(tmp_path, monkeypatch, capsys):
    def fail(*args, **kwargs):
        raise ValueError("Élément de file introuvable : 9")

    monkeypatch.setattr(cli, "validate_queue_item", fail)

    code = main(["--data-dir", str(tmp_path), "ingest", "validate", "9", "rejeté"])

    assert code == 1
    assert "introuvable" in capsys.readouterr().err


def test_ingest_process_refuses_unvalidated_item(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "list_queue", lambda *a, **k: [_item("en attente")])

    def must_not_run(*args, **kwargs):
        raise AssertionError("ne doit pas être appelé")

    monkeypatch.setattr(cli, "process_queue_item", must_not_run)

    code = main(["--data-dir", str(tmp_path), "ingest", "process", "1"])

    assert code == 1
    assert "non validé" in capsys.readouterr().err


def test_ingest_process_prints_result(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "list_queue", lambda *a, **k: [_item()])
    monkeypatch.setattr(
        cli,
        "process_queue_item",
        lambda *a, **k: {"document_id": 4, "chunk_count": 37, "status": "indexé"},
    )

    code = main(["--data-dir", str(tmp_path), "ingest", "process", "1"])

    assert code == 0
    assert "document 4, 37 fragments" in capsys.readouterr().out
