import hashlib
import math

from scientia.core.permissions import Permissions, check_permission

EMBEDDING_DIMENSION = 64


def embed_text(
    text: str,
    permissions: Permissions | None = None,
) -> list[float]:
    check_permission(permissions or Permissions(), "ingest:embed")

    if not text.strip():
        raise ValueError("Le texte à vectoriser ne peut pas être vide")

    digest = hashlib.sha256(text.encode("utf-8")).digest()

    values: list[float] = []

    for index in range(EMBEDDING_DIMENSION):
        byte = digest[index % len(digest)]
        value = (byte / 255.0) * 2.0 - 1.0
        values.append(value)

    norm = math.sqrt(sum(value * value for value in values))

    return [value / norm for value in values]
