import json
import re
import sys
from pathlib import Path

from scientia.chat.context import is_reference_chunk
from scientia.core.config import default_config
from scientia.core.database import connect


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower()


def load_chunks() -> list[tuple[int, str]]:
    connection = connect(default_config())

    try:
        model = connection.execute(
            "SELECT embedding_model FROM document_chunks "
            "GROUP BY embedding_model ORDER BY COUNT(*) DESC LIMIT 1"
        ).fetchone()

        if model is None:
            return []

        rows = connection.execute(
            "SELECT chunk_index, text FROM document_chunks "
            "WHERE embedding_model = ? ORDER BY chunk_index",
            (model[0],),
        ).fetchall()
    finally:
        connection.close()

    return [
        (row[0], normalize(row[1]))
        for row in rows
        if not is_reference_chunk(row[1])
    ]


def main(args: list[str]) -> None:
    chunks = load_chunks()

    if args:
        needle = normalize(" ".join(args))
        shown = 0

        for index, text in chunks:
            position = text.find(needle)

            if position >= 0 and shown < 6:
                print(index, "…", text[max(0, position - 60) : position + 100])
                shown += 1

        print(f"{sum(1 for _, text in chunks if needle in text)} fragment(s)")
        return

    cases = json.loads(Path("eval/retrieval.json").read_text(encoding="utf-8"))

    for case in cases:
        print(case["question"])

        for expected in case["expected"]:
            target = normalize(expected)
            count = sum(1 for _, text in chunks if target in text)
            print(f"  {count:4d}  {expected}")


if __name__ == "__main__":
    main(sys.argv[1:])
