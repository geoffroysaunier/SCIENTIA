import pytest

from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.ide.validation import validate_python_code


def test_validate_python_code_accepts_valid_code():
    result = validate_python_code(
        "x = 1 + 1",
        permissions=create_permissions("ide:validate"),
    )

    assert result.valid
    assert result.errors == []


def test_validate_python_code_reports_syntax_error():
    result = validate_python_code(
        "def fonction(:",
        permissions=create_permissions("ide:validate"),
    )

    assert not result.valid
    assert result.errors != []


def test_validate_python_code_rejects_empty_code():
    with pytest.raises(ValueError):
        validate_python_code(
            "   ",
            permissions=create_permissions("ide:validate"),
        )


def test_validate_python_code_requires_permission():
    with pytest.raises(PermissionDenied):
        validate_python_code("x = 1")
