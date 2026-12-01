import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.projects.notes import add_note, create_project, list_notes


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_create_project_stores_name(config):
    project = create_project(
        "Projet biologie",
        config=config,
        permissions=create_permissions("projects:write"),
    )

    assert project.id == 1
    assert project.name == "Projet biologie"


def test_add_note_stores_note_in_project(config):
    project = create_project(
        "Projet biologie",
        config=config,
        permissions=create_permissions("projects:write"),
    )

    note = add_note(
        project.id,
        "Observation",
        "Les feuilles sont vertes.",
        config=config,
        permissions=create_permissions("projects:write"),
    )

    notes = list_notes(project.id, config=config)

    assert len(notes) == 1
    assert notes[0].id == note.id
    assert notes[0].title == "Observation"
    assert notes[0].content == "Les feuilles sont vertes."


def test_add_note_requires_existing_project(config):
    with pytest.raises(ValueError):
        add_note(
            999,
            "Titre",
            "Contenu",
            config=config,
            permissions=create_permissions("projects:write"),
        )


def test_add_note_rejects_empty_content(config):
    project = create_project(
        "Projet biologie",
        config=config,
        permissions=create_permissions("projects:write"),
    )

    with pytest.raises(ValueError):
        add_note(
            project.id,
            "Titre",
            "   ",
            config=config,
            permissions=create_permissions("projects:write"),
        )


def test_create_project_requires_permission(config):
    with pytest.raises(PermissionDenied):
        create_project("Projet", config=config)
