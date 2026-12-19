import sys
from pathlib import Path
from typing import TextIO

from scientia.core.database import connect
from scientia.core.permissions import Permissions
from scientia.ingest.embeddings import get_backend
from scientia.ingest.extract import extract_pdf_text
from scientia.ingest.indexing import index_document_text

REINDEX_PERMISSIONS = (
    "ingest:process",
    "ingest:extract",
    "ingest:index",
    "ingest:embed",
)


def stale_document_ids(config=None) -> list[int]:
    model_name = get_backend(config).name
    connection = connect(config)

    try:
        rows = connection.execute(
            """
            SELECT DISTINCT document_id
            FROM document_chunks
            WHERE document_id NOT IN (
                SELECT document_id FROM document_chunks WHERE embedding_model = ?
            )
            ORDER BY document_id
            """,
            (model_name,),
        ).fetchall()

        return [row[0] for row in rows]
    finally:
        connection.close()


def reindex_document(
    document_id: int,
    config=None,
    permissions: Permissions | None = None,
) -> int:
    connection = connect(config)

    try:
        row = connection.execute(
            "SELECT file_path, file_type FROM documents WHERE id = ?",
            (document_id,),
        ).fetchone()
    finally:
        connection.close()

    if row is None:
        raise ValueError(f"Document introuvable : {document_id}")

    file_path = Path(row[0])

    if row[1] != "pdf":
        raise ValueError(f"Le document n'est pas un PDF : {file_path.name}")

    extracted = extract_pdf_text(file_path, permissions=permissions)
    chunks = index_document_text(
        document_id,
        extracted.text,
        config=config,
        permissions=permissions,
    )

    return len(chunks)


def reindex_stale_documents(
    config=None,
    permissions: Permissions | None = None,
    stream: TextIO | None = None,
) -> int:
    granted = (permissions or Permissions()).allowed
    out = stream or sys.stderr
    document_ids = stale_document_ids(config)

    if not document_ids:
        return 0

    model_name = get_backend(config).name
    missing = [name for name in REINDEX_PERMISSIONS if name not in granted]

    if missing:
        print(
            f"{len(document_ids)} document(s) sans index pour le modèle {model_name} ; "
            f"réindexation impossible, permissions manquantes : {', '.join(missing)}",
            file=out,
        )
        return 0

    print(
        f"Réindexation de {len(document_ids)} document(s) pour le modèle {model_name}…",
        file=out,
    )

    done = 0

    for document_id in document_ids:
        try:
            count = reindex_document(document_id, config, permissions)
        except (ValueError, OSError) as error:
            print(f"  document {document_id} non réindexé : {error}", file=out)
            continue

        print(f"  document {document_id} : {count} fragments", file=out)
        done += 1

    return done


def purge_other_models(config=None) -> int:
    model_name = get_backend(config).name
    connection = connect(config)

    try:
        cursor = connection.execute(
            """
            DELETE FROM document_chunks
            WHERE embedding_model != ?
              AND document_id IN (
                  SELECT document_id FROM document_chunks WHERE embedding_model = ?
              )
            """,
            (model_name, model_name),
        )
        connection.commit()

        return cursor.rowcount
    finally:
        connection.close()
