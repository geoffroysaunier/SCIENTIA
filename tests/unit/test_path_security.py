import pytest

from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.security.paths import is_path_inside, safe_join


def test_is_path_inside_accepts_path_inside_base(tmp_path):
    assert is_path_inside(tmp_path, tmp_path / "documents" / "fichier.txt")


def test_is_path_inside_rejects_path_outside_base(tmp_path):
    assert not is_path_inside(tmp_path, tmp_path.parent / "fichier.txt")


def test_safe_join_returns_path_inside_base(tmp_path):
    result = safe_join(
        tmp_path,
        "documents/fichier.txt",
        permissions=create_permissions("files:read"),
    )

    assert result == tmp_path / "documents" / "fichier.txt"


def test_safe_join_rejects_path_traversal(tmp_path):
    with pytest.raises(ValueError):
        safe_join(
            tmp_path,
            "../fichier.txt",
            permissions=create_permissions("files:read"),
        )


def test_safe_join_rejects_empty_path(tmp_path):
    with pytest.raises(ValueError):
        safe_join(
            tmp_path,
            "   ",
            permissions=create_permissions("files:read"),
        )


def test_safe_join_requires_permission(tmp_path):
    with pytest.raises(PermissionDenied):
        safe_join(tmp_path, "documents/fichier.txt")
