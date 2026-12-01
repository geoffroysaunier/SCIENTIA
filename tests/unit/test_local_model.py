import pytest

from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.llm.local import (
    is_local_model_available,
    register_local_model,
)


def test_register_local_model_returns_model(tmp_path):
    model_file = tmp_path / "modele.local"
    model_file.write_bytes(b"modele local fictif")

    model = register_local_model(
        "modele-local",
        model_file,
        permissions=create_permissions("llm:manage"),
    )

    assert model.name == "modele-local"
    assert model.model_path == model_file


def test_register_local_model_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        register_local_model(
            "modele-local",
            tmp_path / "inexistant.local",
            permissions=create_permissions("llm:manage"),
        )


def test_register_local_model_rejects_empty_name(tmp_path):
    model_file = tmp_path / "modele.local"
    model_file.write_bytes(b"modele local fictif")

    with pytest.raises(ValueError):
        register_local_model(
            "   ",
            model_file,
            permissions=create_permissions("llm:manage"),
        )


def test_is_local_model_available_checks_file(tmp_path):
    model_file = tmp_path / "modele.local"
    model_file.write_bytes(b"modele local fictif")

    model = register_local_model(
        "modele-local",
        model_file,
        permissions=create_permissions("llm:manage"),
    )

    assert is_local_model_available(
        model,
        permissions=create_permissions("llm:use"),
    )

    model_file.unlink()

    assert not is_local_model_available(
        model,
        permissions=create_permissions("llm:use"),
    )


def test_register_local_model_requires_permission(tmp_path):
    model_file = tmp_path / "modele.local"
    model_file.write_bytes(b"modele local fictif")

    with pytest.raises(PermissionDenied):
        register_local_model("modele-local", model_file)
