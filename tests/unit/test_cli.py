import pytest

from scientia.cli.main import build_parser, main


def test_cli_accepts_no_arguments():
    assert main([]) == 0


def test_cli_displays_version(capsys):
    with pytest.raises(SystemExit) as error:
        main(["--version"])

    assert error.value.code == 0
    assert "SCIENTIA" in capsys.readouterr().out


def test_cli_builds_parser():
    parser = build_parser()

    assert parser.prog == "scientia"
