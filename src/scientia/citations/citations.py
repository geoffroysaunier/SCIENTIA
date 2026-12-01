from dataclasses import dataclass

from scientia.core.permissions import Permissions, check_permission
from scientia.library.documents import list_documents


@dataclass(frozen=True)
class Citation:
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

    return Citation(
        document_id=document.id,
        text=text,
        page=page,
    )

def export_citations_bibtex(
    citations: list[Citation],
    permissions: Permissions | None = None,
) -> str:
    check_permission(permissions or Permissions(), "citations:export")

    if not citations:
        raise ValueError("Aucune citation à exporter")

    entries: list[str] = []

    for index, citation in enumerate(citations, start=1):
        key = f"document{citation.document_id}_{index}"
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
