import math

import pytest

from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.ingest.embeddings import EMBEDDING_DIMENSION, embed_text


def test_embed_text_returns_normalized_vector():
    embedding = embed_text(
        "Texte à vectoriser",
        permissions=create_permissions("ingest:embed"),
    )

    assert len(embedding) == EMBEDDING_DIMENSION

    norm = math.sqrt(sum(value * value for value in embedding))

    assert norm == pytest.approx(1.0)


def test_embed_text_is_deterministic():
    first = embed_text(
        "Texte à vectoriser",
        permissions=create_permissions("ingest:embed"),
    )
    second = embed_text(
        "Texte à vectoriser",
        permissions=create_permissions("ingest:embed"),
    )

    assert first == second


def test_embed_text_rejects_empty_text():
    with pytest.raises(ValueError):
        embed_text(
            "   ",
            permissions=create_permissions("ingest:embed"),
        )


def test_embed_text_requires_permission():
    with pytest.raises(PermissionDenied):
        embed_text("Texte à vectoriser")
