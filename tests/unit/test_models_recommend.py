import argparse
import importlib

from scientia.chat.profiles import HardwareInfo

cli = importlib.import_module("scientia.cli.main")


def test_recommend_prints_the_profile_that_fits(monkeypatch, capsys):
    monkeypatch.setattr(cli, "detect_hardware", lambda: HardwareInfo(3915, 3346, 16))

    assert cli._run_models_recommend(argparse.Namespace()) == 0

    output = capsys.readouterr().out

    assert "Mémoire disponible : 3346 Mio" in output
    assert "qwen2.5-1.5b : 2300 Mio requis (adapté)" in output
    assert "qwen2.5-3b : 4000 Mio requis (trop lourd)" in output
    assert "Profil conseillé : qwen2.5-1.5b" in output


def test_recommend_reports_missing_memory_when_nothing_fits(monkeypatch, capsys):
    monkeypatch.setattr(cli, "detect_hardware", lambda: HardwareInfo(2829, 1999, 16))

    assert cli._run_models_recommend(argparse.Namespace()) == 0

    output = capsys.readouterr().out

    assert "Profil conseillé" not in output
    assert "il manque 301 Mio pour qwen2.5-1.5b" in output


def test_recommend_picks_the_larger_profile_at_its_memory_threshold(monkeypatch, capsys):
    monkeypatch.setattr(cli, "detect_hardware", lambda: HardwareInfo(4917, 4000, 16))

    assert cli._run_models_recommend(argparse.Namespace()) == 0

    output = capsys.readouterr().out

    assert "qwen2.5-3b : 4000 Mio requis (adapté)" in output
    assert "Profil conseillé : qwen2.5-3b" in output
