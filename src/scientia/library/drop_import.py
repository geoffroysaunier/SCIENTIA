from dataclasses import dataclass, field
from pathlib import Path

from scientia.core.permissions import Permissions, check_permission
from scientia.library.documents import (
    ImportBatch,
    import_directory,
    import_documents,
)


@dataclass(frozen=True)
class DropImportResult:
    imported: list = field(default_factory=list)
    skipped: list = field(default_factory=list)
    errors: list = field(default_factory=list)


def import_dropped_paths(
    paths: list[Path],
    config=None,
    permissions: Permissions | None = None,
) -> DropImportResult:
    check_permission(permissions or Permissions(), "library:import")

    files: list[Path] = []
    directories: list[Path] = []
    errors: list[dict] = []

    for path in paths:
        path = Path(path)

        if path.is_file():
            files.append(path)
        elif path.is_dir():
            directories.append(path)
        else:
            errors.append(
                {
                    "path": str(path),
                    "error": "Chemin introuvable",
                }
            )

    imported: list = []
    skipped: list = []

    if files:
        file_result = import_documents(
            files,
            config=config,
            permissions=permissions,
        )
        imported.extend(file_result.imported)
        skipped.extend(file_result.skipped)

    for directory in directories:
        directory_result = import_directory(
            directory,
            config=config,
            permissions=permissions,
        )
        imported.extend(directory_result.imported)
        skipped.extend(directory_result.skipped)

    return DropImportResult(
        imported=imported,
        skipped=skipped,
        errors=errors,
    )
