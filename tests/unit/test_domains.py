import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.taxonomy.domains import create_domain, list_domains


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_create_domain_creates_root_domain(config):
    domain = create_domain(
        "Physique",
        config=config,
        permissions=create_permissions("taxonomy:write"),
    )

    assert domain.id == 1
    assert domain.name == "Physique"
    assert domain.parent_id is None


def test_create_domain_rejects_duplicate_name(config):
    permissions = create_permissions("taxonomy:write")

    create_domain(
        "Physique",
        config=config,
        permissions=permissions,
    )

    with pytest.raises(ValueError):
        create_domain(
            "Physique",
            config=config,
            permissions=permissions,
        )


def test_create_domain_requires_permission(config):
    with pytest.raises(PermissionDenied):
        create_domain("Physique", config=config)


def test_list_domains_returns_created_domains(config):
    permissions = create_permissions("taxonomy:write")

    create_domain(
        "Physique",
        config=config,
        permissions=permissions,
    )
    create_domain(
        "Chimie",
        config=config,
        permissions=permissions,
    )

    domains = list_domains(config)

    assert len(domains) == 2
    assert [domain.name for domain in domains] == ["Chimie", "Physique"]

def test_create_domain_creates_subdomain(config):
    permissions = create_permissions("taxonomy:write")

    parent = create_domain(
        "Physique",
        config=config,
        permissions=permissions,
    )

    child = create_domain(
        "Mécanique",
        parent_id=parent.id,
        config=config,
        permissions=permissions,
    )

    assert child.parent_id == parent.id

    domains = list_domains(config)

    assert len(domains) == 2

    child_in_list = next(
        domain
        for domain in domains
        if domain.name == "Mécanique"
    )

    assert child_in_list.parent_id == parent.id

def test_create_domain_rejects_unknown_parent(config):
    with pytest.raises(ValueError):
        create_domain(
            "Mécanique",
            parent_id=999,
            config=config,
            permissions=create_permissions("taxonomy:write"),
        )
