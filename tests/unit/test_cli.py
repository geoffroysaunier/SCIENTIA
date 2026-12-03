import pytest

from scientia.cli.main import build_parser, main
from scientia.chat.conversations import list_conversations
from scientia.core.permissions import create_permissions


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


def test_cli_creates_conversation(tmp_path, capsys):
    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "create",
            "--title",
            "Photosynthese",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Conversation créée" in output

    conversations = list_conversations(
        config=None,
        permissions=create_permissions("chat:read"),
    )


def test_cli_lists_conversations(tmp_path, capsys):
    main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "create",
            "--title",
            "Photosynthese",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "list",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Photosynthese" in output


def test_cli_deletes_conversation(tmp_path, capsys):
    main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "create",
            "--title",
            "Photosynthese",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "delete",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Conversation supprimée : 1" in output
