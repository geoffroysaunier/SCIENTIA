from pathlib import Path

from scientia.core.permissions import Permissions, check_permission
from scientia.projects.notes import list_notes


def export_notes_to_markdown(
    project_id: int,
    output_path: str | Path,
    config=None,
    permissions: Permissions | None = None,
) -> Path:
    check_permission(permissions or Permissions(), "export:write")

    notes = list_notes(project_id, config=config)

    if not notes:
        raise ValueError(
            f"Aucune note à exporter pour le projet {project_id}"
        )

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# Notes du projet {project_id}",
        "",
    ]

    for note in notes:
        lines.extend(
            [
                f"## {note.title}",
                "",
                note.content,
                "",
            ]
        )

    output.write_text("\n".join(lines), encoding="utf-8")

    return output
