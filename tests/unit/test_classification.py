import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.taxonomy.classification import suggest_domains
from scientia.taxonomy.domains import create_domain


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_suggest_domains_ranks_matching_domains(config):
    permissions = create_permissions("taxonomy:write")

    physics = create_domain(
        "Physique",
        config=config,
	permissions=permissions,
    )
    chemistry = create_domain(
        "Chimie",
        config=config,
        permissions=permissions,
    )

    suggestions = suggest_domains(
        "Cours de mecanique et energie",
        [physics, chemistry],
        config=config,
        permissions=create_permissions("taxonomy:read"),
    )

    assert len(suggestions) == 1
    assert suggestions[0].domain_id == physics.id
    assert suggestions[0].score == 2
    assert suggestions[0].matched_keywords == ("mecanique", "energie")


def test_suggest_domains_returns_empty_list_without_match(config):
    permissions = create_permissions("taxonomy:write")

    physics = create_domain(
        "Physique",
        config=config,
        permissions=permissions,
    )

    suggestions = suggest_domains(
        "Introduction a la programmation",
        [physics],
        config=config,
        permissions=create_permissions("taxonomy:read"),
    )

    assert suggestions == []


def test_suggest_domains_requires_permission(config):
    with pytest.raises(PermissionDenied):
        suggest_domains(
            "Cours de mecanique",
            [],
            config=config,
        )
