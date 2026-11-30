import pytest

from scientia.core.permissions import (
    PermissionDenied,
    check_permission,
    create_permissions,
)


def test_no_permission_by_default():
    permissions = create_permissions()

    with pytest.raises(PermissionDenied):
        check_permission(permissions, "network:arxiv.org")


def test_allowed_permission_passes():
    permissions = create_permissions("network:arxiv.org")

    check_permission(permissions, "network:arxiv.org")


def test_unknown_permission_is_denied():
    permissions = create_permissions("library:read")

    with pytest.raises(PermissionDenied):
        check_permission(permissions, "library:write")
