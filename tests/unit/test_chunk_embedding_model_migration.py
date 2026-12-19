from scientia.core.config import AppConfig
from scientia.core.database import _migration_15_chunk_embedding_model, connect


def test_document_chunks_has_embedding_model_column(tmp_path):
    connection = connect(AppConfig(data_dir=tmp_path))

    try:
        columns = {
            row[1]: row for row in connection.execute("PRAGMA table_info(document_chunks)").fetchall()
        }
    finally:
        connection.close()

    assert "embedding_model" in columns
    assert columns["embedding_model"][4] == "'legacy-sha256-64'"


def test_embedding_model_migration_can_run_twice(tmp_path):
    connection = connect(AppConfig(data_dir=tmp_path))

    try:
        _migration_15_chunk_embedding_model(connection)
    finally:
        connection.close()
