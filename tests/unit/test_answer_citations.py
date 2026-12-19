from scientia.chat.answers import answer_question
from scientia.core.config import AppConfig
from scientia.core.permissions import create_permissions
from scientia.ingest.indexing import index_document_text
from scientia.library.documents import import_document

LONG_TEXT = " ".join(
    f"Phrase numero {number} sur la thermodynamique quantique et les fluctuations."
    for number in range(40)
)


def test_citations_match_the_chunks_of_the_displayed_passage(tmp_path):
    config = AppConfig(data_dir=tmp_path)
    file = tmp_path / "livre.pdf"
    file.write_bytes(b"contenu")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )
    index_document_text(
        document.id,
        LONG_TEXT,
        config=config,
        permissions=create_permissions("ingest:index", "ingest:embed"),
    )

    answer = answer_question(
        "Phrase numero 20 sur la thermodynamique quantique",
        config=config,
        permissions=create_permissions("chat:answer", "ingest:search", "ingest:embed"),
    )

    chunk_ids = [citation.chunk_id for citation in answer.citations]
    scored = [citation for citation in answer.citations if citation.score is not None]

    assert 2 <= len(answer.citations) <= 3
    assert chunk_ids == sorted(set(chunk_ids))
    assert len(scored) == 1
    assert all(citation.document_id == document.id for citation in answer.citations)
