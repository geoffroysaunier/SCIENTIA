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

from scientia.library.documents import import_document
from scientia.taxonomy.domains import (
    assign_document_to_domains,
    list_document_domains,
)


def test_assign_document_to_multiple_domains(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    permissions = create_permissions("taxonomy:write")

    physics = create_domain(
        "Physique",
        config=config,
        permissions=permissions,
    )
    mathematics = create_domain(
        "Mathematiques",
        config=config,
        permissions=permissions,
    )

    assignments = assign_document_to_domains(
        document.id,
        [physics.id, mathematics.id],
        config=config,
        permissions=permissions,
    )

    assert len(assignments) == 2
    assert {assignment.domain_id for assignment in assignments} == {
        physics.id,
        mathematics.id,
    }

    stored = list_document_domains(document.id, config=config)

    assert len(stored) == 2


def test_assign_document_to_unknown_domain_raises_error(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    with pytest.raises(ValueError):
        assign_document_to_domains(
            document.id,
            [999],
            config=config,
            permissions=create_permissions("taxonomy:write"),
        )


def test_assign_document_to_domains_requires_permission(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    with pytest.raises(PermissionDenied):
        assign_document_to_domains(
            document.id,
            [],
            config=config,
        )

from scientia.taxonomy.domains import delete_domain, rename_domain


def test_rename_domain_updates_name(config):
    permissions = create_permissions("taxonomy:write")

    domain = create_domain(
        "Physique",
        config=config,
        permissions=permissions,
    )

    renamed = rename_domain(
        domain.id,
        "Physique classique",
        config=config,
        permissions=permissions,
    )

    assert renamed.name == "Physique classique"

    domains = list_domains(config)

    assert domains[0].name == "Physique classique"


def test_rename_domain_rejects_duplicate_name(config):
    permissions = create_permissions("taxonomy:write")

    physics = create_domain(
        "Physique",
        config=config,
        permissions=permissions,
    )
    create_domain(
        "Chimie",
        config=config,
        permissions=permissions,
    )

    with pytest.raises(ValueError):
        rename_domain(
            physics.id,
            "Chimie",
            config=config,
            permissions=permissions,
        )


def test_delete_domain_removes_empty_domain(config):
    permissions = create_permissions("taxonomy:write")

    domain = create_domain(
        "Physique",
        config=config,
        permissions=permissions,
    )

    delete_domain(
        domain.id,
        config=config,
        permissions=permissions,
    )

    assert list_domains(config) == []


def test_delete_domain_rejects_domain_with_children(config):
    permissions = create_permissions("taxonomy:write")

    parent = create_domain(
        "Physique",
        config=config,
        permissions=permissions,
    )
    create_domain(
        "Mécanique",
        parent_id=parent.id,
        config=config,
        permissions=permissions,
    )

    with pytest.raises(ValueError):
        delete_domain(
            parent.id,
            config=config,
            permissions=permissions,
        )

from scientia.taxonomy.domains import merge_domains


def test_merge_domains_moves_documents_and_children(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    permissions = create_permissions("taxonomy:write")

    source = create_domain(
        "Mecanique",
        config=config,
        permissions=permissions,
    )
    target = create_domain(
        "Physique",
        config=config,
        permissions=permissions,
    )
    child = create_domain(
        "Statique",
        parent_id=source.id,
        config=config,
        permissions=permissions,
    )

    assign_document_to_domains(
        document.id,
        [source.id],
        config=config,
        permissions=permissions,
    )

    merged = merge_domains(
        source.id,
        target.id,
        config=config,
        permissions=permissions,
    )

    assert merged.id == target.id

    domains = list_domains(config)
    domain_names = [domain.name for domain in domains]

    assert "Mecanique" not in domain_names
    assert "Physique" in domain_names
    assert "Statique" in domain_names

    assignments = list_document_domains(document.id, config=config)

    assert [assignment.domain_id for assignment in assignments] == [target.id]

    child_in_list = next(
        domain
        for domain in domains
        if domain.name == "Statique"
    )

    assert child_in_list.parent_id == target.id


def test_merge_domains_rejects_same_domain(config):
    permissions = create_permissions("taxonomy:write")

    domain = create_domain(
        "Physique",
        config=config,
        permissions=permissions,
    )

    with pytest.raises(ValueError):
        merge_domains(
            domain.id,
            domain.id,
            config=config,
            permissions=permissions,
        )
