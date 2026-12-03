import argparse
from pathlib import Path

from scientia.chat.conversations import (
    create_conversation,
    delete_conversation,
    list_conversations,
)
from scientia.core.config import AppConfig
from scientia.core.permissions import create_permissions

SCIENTIA_VERSION = "0.1.0"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scientia",
        description="Assistant scientifique local et auditable",
    )

    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Répertoire de données SCIENTIA",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"SCIENTIA {SCIENTIA_VERSION}",
    )

    subparsers = parser.add_subparsers(dest="command")

    chat_parser = subparsers.add_parser(
        "chat",
        help="Gérer les conversations scientifiques",
    )

    chat_subparsers = chat_parser.add_subparsers(dest="chat_command")

    create_parser = chat_subparsers.add_parser(
        "create",
        help="Créer une conversation",
    )
    create_parser.add_argument(
        "--title",
        required=True,
        help="Titre de la conversation",
    )

    chat_subparsers.add_parser(
        "list",
        help="Lister les conversations",
    )

    delete_parser = chat_subparsers.add_parser(
        "delete",
        help="Supprimer une conversation",
    )
    delete_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant de la conversation",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    config = (
        AppConfig(data_dir=args.data_dir)
        if args.data_dir is not None
        else None
    )

    if args.command == "chat":
        if args.chat_command == "create":
            conversation = create_conversation(
                args.title,
                config=config,
                permissions=create_permissions("chat:write"),
            )
            print(f"Conversation créée : {conversation.id}")

        elif args.chat_command == "list":
            conversations = list_conversations(
                config=config,
                permissions=create_permissions("chat:read"),
            )

            for conversation in conversations:
                print(
                    f"{conversation.id}\t{conversation.title}"
                )

        elif args.chat_command == "delete":
            delete_conversation(
                args.id,
                config=config,
                permissions=create_permissions("chat:delete"),
            )
            print(f"Conversation supprimée : {args.id}")

    return 0
