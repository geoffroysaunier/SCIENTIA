import sqlite3

from scientia.core.config import AppConfig
from scientia.core.database import connect


def test_connect_creates_database_file(tmp_path):
    config = AppConfig(data_dir=tmp_path)

    connection = connect(config)

    assert (tmp_path / "scientia.db").exists()
    connection.close()


def test_connect_creates_expected_tables(tmp_path):
    config = AppConfig(data_dir=tmp_path)
    connection = connect(config)

    tables = {
        row[0]
        for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )
    }

    assert {
        "documents",
        "passages",
        "domains",
        "document_domains",
    } <= tables

    connection.close()


def test_document_hash_is_unique(tmp_path):
    config = AppConfig(data_dir=tmp_path)
    connection = connect(config)

    connection.execute(
        """
        INSERT INTO documents (title, file_path, file_hash, file_type)
        VALUES (?, ?, ?, ?)
        """,
        ("Cours", "/tmp/cours.pdf", "hash-1", "pdf"),
    )
    connection.commit()

    try:
        connection.execute(
            """
            INSERT INTO documents (title, file_path, file_hash, file_type)
            VALUES (?, ?, ?, ?)
            """,
            ("Doublon", "/tmp/doublon.pdf", "hash-1", "pdf"),
        )
        connection.commit()
    except sqlite3.IntegrityError:
        pass
    else:
        raise AssertionError("Le hash dupliqué aurait dû être refusé")

    count = connection.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
    assert count == 1

    connection.close()
