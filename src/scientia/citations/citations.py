from dataclasses import dataclass

from scientia.core.database import connect
from scientia.core.permissions import (
    Permissions,
    check_permission,
)
from scientia.library.documents import list_documents


@dataclass(frozen=True)
class Citation:
    id: int
    document_id: int
    text: str
    page: int | None


def create_citation(
    document_id: int,
    config=None,
    permissions: Permissions | None = None,
    page: int | None = None,
) -> Citation:
    check_permission(permissions or Permissions(), "citations:create")

    if page is not None and page <= 0:
        raise ValueError("Le numéro de page doit être strictement positif")

    documents = list_documents(config)

    document = next(
        (
            item
            for item in documents
            if item.id == document_id
        ),
        None,
    )

    if document is None:
        raise ValueError(f"Document introuvable : {document_id}")

    if page is None:
        text = f"{document.title}."
    else:
        text = f"{document.title}, p. {page}."

    connection = connect(config)

    try:
        cursor = connection.execute(
            """
            INSERT INTO citations (document_id, text, page)
            VALUES (?, ?, ?)
            """,
            (document.id, text, page),
        )
        connection.commit()

        citation_id = cursor.lastrowid

        if citation_id is None:
            raise RuntimeError("Insertion de la citation sans identifiant")

        return Citation(
            id=citation_id,
            document_id=document.id,
            text=text,
            page=page,
        )
    finally:
        connection.close()

def list_citations(
    config=None,
    permissions: Permissions | None = None,
    document_id: int | None = None,
    query: str | None = None,
) -> list[Citation]:
    check_permission(permissions or Permissions(), "citations:read")

    connection = connect(config)

    try:
        clauses = []
        parameters: list[object] = []

        if document_id is not None:
            clauses.append("document_id = ?")
            parameters.append(document_id)

        if query is not None:
            clauses.append("text LIKE ?")
            parameters.append(f"%{query}%")

        where = ""

        if clauses:
            where = f"WHERE {' AND '.join(clauses)}"

        rows = connection.execute(
            f"""
            SELECT id, document_id, text, page
            FROM citations
            {where}
            ORDER BY id
            """,
            parameters,
        ).fetchall()

        return [
            Citation(
                id=row[0],
                document_id=row[1],
                text=row[2],
                page=row[3],
            )
            for row in rows
        ]
    finally:
        connection.close()

def count_citations(
    config=None,
    permissions: Permissions | None = None,
    document_id: int | None = None,
    query: str | None = None,
) -> int:
    check_permission(permissions or Permissions(), "citations:read")

    connection = connect(config)

    try:
        clauses = []
        parameters: list[object] = []

        if document_id is not None:
            clauses.append("document_id = ?")
            parameters.append(document_id)

        if query is not None:
            clauses.append("text LIKE ?")
            parameters.append(f"%{query}%")

        where = ""

        if clauses:
            where = f"WHERE {' AND '.join(clauses)}"

        row = connection.execute(
            f"""
            SELECT COUNT(*)
            FROM citations
            {where}
            """,
            parameters,
        ).fetchone()

        return int(row[0])
    finally:
        connection.close()

def get_citation(
    citation_id: int,
    config=None,
    permissions: Permissions | None = None,
) -> Citation:
    check_permission(permissions or Permissions(), "citations:read")

    connection = connect(config)

    try:
        row = connection.execute(
            """
            SELECT id, document_id, text, page
            FROM citations
            WHERE id = ?
            """,
            (citation_id,),
        ).fetchone()

        if row is None:
            raise ValueError(f"Citation introuvable : {citation_id}")

        return Citation(
            id=row[0],
            document_id=row[1],
            text=row[2],
            page=row[3],
        )
    finally:
        connection.close()

def update_citation(
    citation_id: int,
    config=None,
    permissions: Permissions | None = None,
    page: int | None = None,
) -> Citation:
    check_permission(permissions or Permissions(), "citations:update")

    if page is not None and page <= 0:
        raise ValueError("La page doit être strictement positive.")

    connection = connect(config)

    try:
        row = connection.execute(
            """
            SELECT id, document_id, text, page
            FROM citations
            WHERE id = ?
            """,
            (citation_id,),
        ).fetchone()

        if row is None:
            raise ValueError(f"Citation introuvable : {citation_id}")

        updated_page = page if page is not None else row[3]

        connection.execute(
            """
            UPDATE citations
            SET page = ?
            WHERE id = ?
            """,
            (updated_page, citation_id),
        )
        connection.commit()

        return Citation(
            id=row[0],
            document_id=row[1],
            text=row[2],
            page=updated_page,
        )
    finally:
        connection.close()

def delete_citation(
    citation_id: int,
    config=None,
    permissions: Permissions | None = None,
) -> None:
    check_permission(permissions or Permissions(), "citations:delete")

    connection = connect(config)

    try:
        cursor = connection.execute(
            "DELETE FROM citations WHERE id = ?",
            (citation_id,),
        )
        connection.commit()

        if cursor.rowcount != 1:
            raise ValueError(f"Citation introuvable : {citation_id}")
    finally:
        connection.close()

def export_citations_bibtex(
    citations: list[Citation],
    permissions: Permissions | None = None,
) -> str:
    check_permission(permissions or Permissions(), "citations:export")

    if not citations:
        raise ValueError("Aucune citation à exporter")

    entries: list[str] = []

    for index, citation in enumerate(citations, start=1):
        key = f"citation{citation.id}"
        title = citation.text.rstrip(".")

        entries.append(
            "\n".join(
                [
                    "@misc{" + key + ",",
                    f"  title = {{{title}}},",
                    f"  note = {{Document SCIENTIA #{citation.document_id}}},",
                    "}",
                ]
            )
        )

    return "\n\n".join(entries) + "\n"
