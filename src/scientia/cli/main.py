import argparse

SCIENTIA_VERSION = "0.1.0"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scientia",
        description="Assistant scientifique local et auditable",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"SCIENTIA {SCIENTIA_VERSION}",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    parser.parse_args(argv)
    return 0
