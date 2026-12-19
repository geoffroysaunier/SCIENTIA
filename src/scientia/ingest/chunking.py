from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    index: int
    text: str


def _last_space(text: str, low: int, high: int) -> int:
    for position in range(high - 1, low - 1, -1):
        if text[position].isspace():
            return position
    return -1


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200,
) -> list[TextChunk]:
    if chunk_size <= 0:
        raise ValueError("La taille de fragment doit être strictement positive")

    if overlap < 0:
        raise ValueError("Le chevauchement ne peut pas être négatif")

    if overlap >= chunk_size:
        raise ValueError(
            "Le chevauchement doit être strictement inférieur à la taille de fragment"
        )

    text = text.strip()

    if not text:
        return []

    chunks: list[TextChunk] = []
    start = 0
    index = 0

    while start < len(text):
        end = start + chunk_size

        if end < len(text) and not text[end].isspace():
            cut = _last_space(text, start + chunk_size // 2, end)
            if cut > 0:
                end = cut

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(
                TextChunk(
                    index=index,
                    text=chunk,
                )
            )
            index += 1

        if end >= len(text):
            break

        next_start = end - overlap
        position = next_start
        while position < end and not text[position].isspace():
            position += 1
        if position < end:
            next_start = position

        if next_start <= start:
            next_start = end

        start = next_start

    return chunks
