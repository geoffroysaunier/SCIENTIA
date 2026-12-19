from scientia.acquisition.stage import StagedCandidate, StageRefusedError
from scientia.cli import main as cli
from scientia.cli.main import main

ARGS = ["acquire", "stage", "5"]


def test_acquire_stage_prints_result(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(
        cli,
        "stage_candidate",
        lambda *a, **k: StagedCandidate(candidate_id=5, document_id=7, queue_id=3),
    )

    code = main(["--data-dir", str(tmp_path), *ARGS])

    out = capsys.readouterr().out
    assert code == 0
    assert "document 7" in out
    assert "n° 3" in out


def test_acquire_stage_reports_refusal(tmp_path, monkeypatch, capsys):
    def refuse(*args, **kwargs):
        raise StageRefusedError("Statut non transmissible : suggéré")

    monkeypatch.setattr(cli, "stage_candidate", refuse)

    code = main(["--data-dir", str(tmp_path), *ARGS])

    assert code == 1
    assert "Statut non transmissible" in capsys.readouterr().err
