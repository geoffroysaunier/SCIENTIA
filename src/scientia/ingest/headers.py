import re
from collections import Counter

MIN_PAGES = 5
MIN_REPEATS = 3

_DIGITS = re.compile(r"\d+")
_BARE_PAGE_NUMBER = re.compile(r"^(\d{1,4}|[ivxlc]{1,6})$", re.IGNORECASE)
_EDGE_NUMBER = re.compile(r"^\d{1,4}\s|\s\d{1,4}$")


def _skeleton(line: str) -> str:
    return _DIGITS.sub("#", line)


def _is_bare_page_number(line: str) -> bool:
    return bool(_BARE_PAGE_NUMBER.match(line))


def _is_running_header(line: str) -> bool:
    letters = [char for char in line if char.isalpha()]

    if len(letters) < 4 or not _EDGE_NUMBER.search(line):
        return False

    return sum(char.isupper() for char in letters) / len(letters) >= 0.8


def _is_repeatable(line: str) -> bool:
    return len(line) >= 10 and " " in line


def _repeated_skeletons(lines: list[str]) -> set[str]:
    counts = Counter(_skeleton(line) for line in lines if _is_repeatable(line))

    return {skeleton for skeleton, count in counts.items() if count >= MIN_REPEATS}


def _edges(text: str) -> tuple[list[str], int, int] | None:
    lines = text.splitlines()
    filled = [index for index, line in enumerate(lines) if line.strip()]

    if not filled:
        return None

    return lines, filled[0], filled[-1]


def strip_running_headers(pages: list[str]) -> list[str]:
    parsed = [_edges(text) for text in pages]
    repeated_first: set[str] = set()
    repeated_last: set[str] = set()

    if len(pages) >= MIN_PAGES:
        repeated_first = _repeated_skeletons(
            [edges[0][edges[1]].strip() for edges in parsed if edges]
        )
        repeated_last = _repeated_skeletons(
            [edges[0][edges[2]].strip() for edges in parsed if edges]
        )

    cleaned: list[str] = []

    for text, edges in zip(pages, parsed, strict=True):
        if edges is None:
            cleaned.append(text)
            continue

        lines, first, last = edges
        dropped: set[int] = set()
        first_line = lines[first].strip()
        last_line = lines[last].strip()

        if (
            _is_bare_page_number(first_line)
            or _is_running_header(first_line)
            or _skeleton(first_line) in repeated_first
        ):
            dropped.add(first)

        if last != first and (
            _is_bare_page_number(last_line) or _skeleton(last_line) in repeated_last
        ):
            dropped.add(last)

        cleaned.append(
            "\n".join(line for index, line in enumerate(lines) if index not in dropped)
        )

    return cleaned
