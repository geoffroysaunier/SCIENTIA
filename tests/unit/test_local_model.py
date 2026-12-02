import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.llm.local import (
    is_local_model_available,
    list_local_models,
    register_local_model,
)


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_register_local_model_returns_model(config, tmp_path):
    model_file = tmp_path / "modele.local"
    model_file.write_bytes(b"modele local fictif")

    model = register_local_model(
        "modele-local",
        model_file,
        config=config,
        permissions=create_permissions("llm:manage"),
    )

    assert model.name == "modele-local"
    assert model.model_path == model_file


def test_register_local_model_rejects_missing_file(config, tmp_path):
    with pytest.raises(FileNotFoundError):
        register_local_model(
            "modele-local",
            tmp_path / "inexistant.local",
            config=config,
            permissions=create_permissions("llm:manage"),
        )


def test_register_local_model_rejects_empty_name(config, tmp_path):
    model_file = tmp_path / "modele.local"
    model_file.write_bytes(b"modele local fictif")

    with pytest.raises(ValueError):
        register_local_model(
            "   ",
            model_file,
            config=config,
            permissions=create_permissions("llm:manage"),
        )


def test_is_local_model_available_checks_file(config, tmp_path):
    model_file = tmp_path / "modele.local"
    model_file.write_bytes(b"modele local fictif")

    model = register_local_model(
        "modele-local",
        model_file,
        config=config,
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


def test_register_local_model_requires_permission(config, tmp_path):
    model_file = tmp_path / "modele.local"
    model_file.write_bytes(b"modele local fictif")

    with pytest.raises(PermissionDenied):
        register_local_model(
            "modele-local",
            model_file,
            config=config,
        )


def test_register_local_model_persists_model(config, tmp_path):
    model_file = tmp_path / "modele.local"
    model_file.write_bytes(b"modele local fictif")

    model = register_local_model(
        "modele-local",
        model_file,
        config=config,
        permissions=create_permissions("llm:manage"),
    )

    models = list_local_models(
        config=config,
        permissions=create_permissions("llm:read"),
    )

    assert len(models) == 1
    assert models[0].name == model.name
    assert models[0].model_path == model.model_path


def test_list_local_models_requires_permission(config):
    with pytest.raises(PermissionDenied):
        list_local_models(config=config)
