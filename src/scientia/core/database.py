import sqlite3

from scientia.core.config import AppConfig, default_config
from scientia.core.migrations import Migration, apply_migrations

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    file_path TEXT NOT NULL,
    file_hash TEXT NOT NULL UNIQUE,
    file_type TEXT NOT NULL,
    imported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status TEXT NOT NULL DEFAULT 'deposé'
);

CREATE TABLE IF NOT EXISTS passages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    page INTEGER,
    section TEXT,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS domains (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    parent_id INTEGER REFERENCES domains(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS document_domains (
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    domain_id INTEGER NOT NULL REFERENCES domains(id) ON DELETE CASCADE,
    PRIMARY KEY (document_id, domain_id)
);

CREATE TABLE IF NOT EXISTS citations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    text TEXT NOT NULL,
    page INTEGER,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def _migration_1_baseline(connection: sqlite3.Connection) -> None:
    connection.executescript(SCHEMA)


def _migration_2_tags(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )


def _migration_3_projects(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS project_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES projects(id)
        )
        """
    )


def _migration_4_audit_events(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS audit_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            subject TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )


def _migration_5_local_models(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS local_models (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            model_path TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )


def _migration_6_scientific_claims(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS scientific_claims (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            claim TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'non_verifie',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (document_id) REFERENCES documents(id)
        )
        """
    )


def _migration_7_conversations(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id)
        )
        """
    )


def _migration_8_ingestion(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS ingestion_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL UNIQUE,
            status TEXT NOT NULL DEFAULT 'en_attente',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (document_id) REFERENCES documents(id)
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS document_chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            chunk_index INTEGER NOT NULL,
            text TEXT NOT NULL,
            embedding TEXT NOT NULL,
            UNIQUE (document_id, chunk_index),
            FOREIGN KEY (document_id) REFERENCES documents(id)
        )
        """
    )


def _migration_9_import_errors(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS import_errors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_path TEXT NOT NULL,
            error_type TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )


def _migration_10_document_history(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS document_versions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            version_number INTEGER NOT NULL,
            file_path TEXT NOT NULL,
            file_hash TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (document_id, version_number)
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS document_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            event_type TEXT NOT NULL,
            detail TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )


def _migration_11_indexing_status(connection: sqlite3.Connection) -> None:
    columns = {row[1] for row in connection.execute("PRAGMA table_info(documents)").fetchall()}

    if "indexing_status" not in columns:
        connection.execute(
            "ALTER TABLE documents ADD COLUMN indexing_status TEXT NOT NULL DEFAULT 'non indexé'"
        )


def _migration_12_domains_created_at(connection: sqlite3.Connection) -> None:
    columns = {row[1] for row in connection.execute("PRAGMA table_info(domains)").fetchall()}

    if "created_at" not in columns:
        connection.execute("ALTER TABLE domains ADD COLUMN created_at TEXT NOT NULL DEFAULT ''")


def _migration_13_acquisition_candidates(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS acquisition_candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            openalex_id TEXT NOT NULL,
            title TEXT NOT NULL,
            title_normalized TEXT NOT NULL,
            authors TEXT NOT NULL DEFAULT '',
            year INTEGER,
            work_type TEXT NOT NULL,
            doi TEXT,
            source TEXT NOT NULL DEFAULT 'openalex',
            citations INTEGER NOT NULL DEFAULT 0,
            oa_status TEXT,
            license TEXT,
            version TEXT,
            pdf_url TEXT,
            landing_url TEXT,
            domain TEXT,
            status TEXT NOT NULL DEFAULT 'suggéré',
            note TEXT NOT NULL DEFAULT '',
            suggested_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.execute(
        "CREATE INDEX IF NOT EXISTS idx_acquisition_candidates_doi ON acquisition_candidates(doi)"
    )
    connection.execute(
        "CREATE INDEX IF NOT EXISTS idx_acquisition_candidates_title "
        "ON acquisition_candidates(title_normalized, year)"
    )


def _migration_14_acquisition_downloads(connection: sqlite3.Connection) -> None:
    columns = {
        row[1] for row in connection.execute("PRAGMA table_info(acquisition_candidates)").fetchall()
    }

    for name, definition in (
        ("local_path", "TEXT"),
        ("sha256", "TEXT"),
        ("size_bytes", "INTEGER"),
        ("page_count", "INTEGER"),
        ("downloaded_at", "TEXT"),
    ):
        if name not in columns:
            connection.execute(f"ALTER TABLE acquisition_candidates ADD COLUMN {name} {definition}")


def _migration_15_chunk_embedding_model(connection: sqlite3.Connection) -> None:
    columns = {
        row[1] for row in connection.execute("PRAGMA table_info(document_chunks)").fetchall()
    }

    if "embedding_model" in columns:
        return

    connection.execute(
        """
        ALTER TABLE document_chunks
        ADD COLUMN embedding_model TEXT NOT NULL DEFAULT 'legacy-sha256-64'
        """
    )


def _migration_16_chunks_per_model(connection: sqlite3.Connection) -> None:
    row = connection.execute(
        "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'document_chunks'"
    ).fetchone()

    if row is None or "embedding_model, chunk_index" in row[0]:
        return

    tables = connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()

    for table in tables:
        references = connection.execute(f'PRAGMA foreign_key_list("{table[0]}")').fetchall()

        if any(reference[2] == "document_chunks" for reference in references):
            raise RuntimeError(f"Table liée à document_chunks : {table[0]}")

    connection.execute("DROP TABLE IF EXISTS document_chunks_new")
    connection.execute(
        """
        CREATE TABLE document_chunks_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            chunk_index INTEGER NOT NULL,
            text TEXT NOT NULL,
            embedding TEXT NOT NULL,
            embedding_model TEXT NOT NULL DEFAULT 'legacy-sha256-64',
            UNIQUE (document_id, embedding_model, chunk_index),
            FOREIGN KEY (document_id) REFERENCES documents(id)
        )
        """
    )
    connection.execute(
        """
        INSERT INTO document_chunks_new
            (id, document_id, chunk_index, text, embedding, embedding_model)
        SELECT id, document_id, chunk_index, text, embedding, embedding_model
        FROM document_chunks
        """
    )
    connection.execute("DROP TABLE document_chunks")
    connection.execute("ALTER TABLE document_chunks_new RENAME TO document_chunks")


def _migration_17_chunks_fulltext(connection: sqlite3.Connection) -> None:
    exists = connection.execute(
        "SELECT 1 FROM sqlite_master WHERE name = 'chunks_fts'"
    ).fetchone()

    if exists is not None:
        return

    connection.execute(
        """
        CREATE VIRTUAL TABLE chunks_fts USING fts5(
            text,
            content='document_chunks',
            content_rowid='id',
            tokenize='unicode61 remove_diacritics 2'
        )
        """
    )
    connection.execute(
        """
        CREATE TRIGGER chunks_fts_insert AFTER INSERT ON document_chunks BEGIN
            INSERT INTO chunks_fts(rowid, text) VALUES (new.id, new.text);
        END
        """
    )
    connection.execute(
        """
        CREATE TRIGGER chunks_fts_delete AFTER DELETE ON document_chunks BEGIN
            INSERT INTO chunks_fts(chunks_fts, rowid, text)
            VALUES ('delete', old.id, old.text);
        END
        """
    )
    connection.execute(
        """
        CREATE TRIGGER chunks_fts_update AFTER UPDATE ON document_chunks BEGIN
            INSERT INTO chunks_fts(chunks_fts, rowid, text)
            VALUES ('delete', old.id, old.text);
            INSERT INTO chunks_fts(rowid, text) VALUES (new.id, new.text);
        END
        """
    )
    connection.execute("INSERT INTO chunks_fts(chunks_fts) VALUES ('rebuild')")


MIGRATIONS: list[Migration] = [
    _migration_1_baseline,
    _migration_2_tags,
    _migration_3_projects,
    _migration_4_audit_events,
    _migration_5_local_models,
    _migration_6_scientific_claims,
    _migration_7_conversations,
    _migration_8_ingestion,
    _migration_9_import_errors,
    _migration_10_document_history,
    _migration_11_indexing_status,
    _migration_12_domains_created_at,
    _migration_13_acquisition_candidates,
    _migration_14_acquisition_downloads,
    _migration_15_chunk_embedding_model,
    _migration_16_chunks_per_model,
    _migration_17_chunks_fulltext,
]


def connect(config: AppConfig | None = None) -> sqlite3.Connection:
    config = config or default_config()
    config.data_dir.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(config.data_dir / "scientia.db")
    connection.execute("PRAGMA foreign_keys = ON")
    apply_migrations(connection, MIGRATIONS)
    return connection
