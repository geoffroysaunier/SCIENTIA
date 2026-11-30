import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.taxonomy.tags import create_tag, list_tags


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_create_tag_creates_free_tag(config):
    tag = create_tag(
        "mécanique quantique",
        config=config,
        permissions=create_permissions("taxonomy:write"),
    )

    assert tag.id == 1
    assert tag.name == "mécanique quantique"


def test_create_tag_rejects_duplicate_name(config):
    permissions = create_permissions("taxonomy:write")

    create_tag(
        "mécanique quantique",
        config=config,
        permissions=permissions,
    )

    with pytest.raises(ValueError):
        create_tag(
            "mécanique quantique",
            config=config,
            permissions=permissions,
        )


def test_create_tag_requires_permission(config):
    with pytest.raises(PermissionDenied):
        create_tag("mécanique quantique", config=config)


def test_list_tags_returns_created_tags(config):
    permissions = create_permissions("taxonomy:write")

    create_tag(
        "mécanique quantique",
        config=config,
        permissions=permissions,
    )
    create_tag(
        "thermodynamique",
        config=config,
        permissions=permissions,
    )

    tags = list_tags(config)

    assert len(tags) == 2
    assert [tag.name for tag in tags] == [
        "mécanique quantique",
        "thermodynamique",
    ]
