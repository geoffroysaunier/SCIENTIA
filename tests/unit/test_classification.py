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

from scientia.library.documents import get_document_history, import_document
from scientia.taxonomy.classification import correct_document_classification
from scientia.taxonomy.domains import list_document_domains


def test_correct_document_classification_assigns_domains_and_records_history(
    config,
    tmp_path,
):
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
    chemistry = create_domain(
        "Chimie",
        config=config,
        permissions=permissions,
    )

    corrected = correct_document_classification(
        document.id,
        [physics.id, chemistry.id],
        "Correction humaine après vérification",
        config=config,
        permissions=permissions,
    )

    assert corrected == [physics.id, chemistry.id]

    assignments = list_document_domains(document.id, config=config)
    assignment_ids = [assignment.domain_id for assignment in assignments]

    assert assignment_ids == [physics.id, chemistry.id]

    history = get_document_history(document.id, config=config)
    event_types = [event.event_type for event in history]

    assert "classification corrigée" in event_types


def test_correct_document_classification_requires_permission(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    with pytest.raises(PermissionDenied):
        correct_document_classification(
            document.id,
            [],
            "Correction humaine",
            config=config,
        )

from scientia.taxonomy.classification import get_classification_history


def test_classification_history_records_human_correction(config, tmp_path):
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

    correct_document_classification(
        document.id,
        [physics.id],
        "Domaine corrigé après vérification",
        config=config,
        permissions=permissions,
    )

    history = get_classification_history(document.id, config=config)

    assert len(history) == 1
    assert history[0]["event_type"] == "classification corrigée"
    assert history[0]["detail"] == "Domaine corrigé après vérification"


def test_classification_history_is_empty_without_correction(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    history = get_classification_history(document.id, config=config)

    assert history == []
