import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.taxonomy.domains import create_domain
from scientia.taxonomy.tree import build_domain_tree, flatten_domain_tree


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_build_domain_tree_returns_hierarchy(config):
    permissions = create_permissions("taxonomy:write")

    physics = create_domain(
        "Physique",
        config=config,
        permissions=permissions,
    )
    mechanics = create_domain(
        "Mecanique",
        parent_id=physics.id,
        config=config,
        permissions=permissions,
    )
    chemistry = create_domain(
        "Chimie",
        config=config,
        permissions=permissions,
    )

    tree = build_domain_tree(
        config=config,
        permissions=create_permissions("taxonomy:read"),
    )

    assert len(tree) == 2

    physics_node = next(
        node
        for node in tree
        if node.domain.id == physics.id
    )

    assert [child.domain.id for child in physics_node.children] == [
        mechanics.id
    ]

    chemistry_node = next(
        node
        for node in tree
        if node.domain.id == chemistry.id
    )

    assert chemistry_node.children == []


def test_flatten_domain_tree_returns_domains_with_depth(config):
    permissions = create_permissions("taxonomy:write")

    physics = create_domain(
        "Physique",
        config=config,
        permissions=permissions,
    )
    mechanics = create_domain(
        "Mecanique",
        parent_id=physics.id,
        config=config,
        permissions=permissions,
    )

    tree = build_domain_tree(
        config=config,
        permissions=create_permissions("taxonomy:read"),
    )

    flattened = flatten_domain_tree(tree)

    assert [(domain.id, depth) for domain, depth in flattened] == [
        (physics.id, 0),
        (mechanics.id, 1),
    ]


def test_build_domain_tree_requires_permission(config):
    with pytest.raises(PermissionDenied):
        build_domain_tree(config=config)
