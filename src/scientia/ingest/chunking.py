from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    index: int
    text: str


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

        start = end - overlap

    return chunks
