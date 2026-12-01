import pytest

from scientia.core.config import AppConfig

from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.export.markdown import export_notes_to_markdown
from scientia.projects.notes import add_note, create_project


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


@pytest.fixture
def project_with_notes(config):
    project = create_project(
        "Projet export",
        config=config,
        permissions=create_permissions("projects:write"),
    )

    add_note(
        project.id,
        "Observation",
        "Les feuilles sont vertes.",
        config=config,
        permissions=create_permissions("projects:write"),
    )

    add_note(
        project.id,
        "Hypothèse",
        "La lumière influence la croissance.",
        config=config,
        permissions=create_permissions("projects:write"),
    )

    return project


def test_export_notes_to_markdown_creates_file(config, project_with_notes):
    output_path = config.data_dir / "rapport.md"

    exported = export_notes_to_markdown(
        project_with_notes.id,
        output_path,
        config=config,
        permissions=create_permissions("export:write"),
    )

    content = exported.read_text(encoding="utf-8")

    assert exported == output_path
    assert "# Notes du projet 1" in content
    assert "## Observation" in content
    assert "Les feuilles sont vertes." in content
    assert "## Hypothèse" in content
    assert "La lumière influence la croissance." in content


def test_export_notes_rejects_project_without_notes(config):
    project = create_project(
        "Projet vide",
        config=config,
        permissions=create_permissions("projects:write"),
    )

    with pytest.raises(ValueError):
        export_notes_to_markdown(
            project.id,
            config.data_dir / "rapport.md",
            config=config,
            permissions=create_permissions("export:write"),
        )


def test_export_notes_requires_permission(config, project_with_notes):
    with pytest.raises(PermissionDenied):
        export_notes_to_markdown(
            project_with_notes.id,
            config.data_dir / "rapport.md",
            config=config,
        )
