import sqlite3

import pytest

from scientia.core.config import AppConfig
from scientia.core.database import MIGRATIONS, connect
from scientia.core.migrations import MigrationError, apply_migrations, current_version


def test_connect_sets_schema_version(tmp_path):
    connection = connect(AppConfig(data_dir=tmp_path))
    try:
        assert current_version(connection) == len(MIGRATIONS)
    finally:
        connection.close()


def test_existing_unversioned_database_is_upgraded(tmp_path):
    config = AppConfig(data_dir=tmp_path)
    first = connect(config)
    first.execute("PRAGMA user_version = 0")
    first.execute("INSERT INTO domains (name) VALUES ('Physique')")
    first.commit()
    first.close()

    second = connect(config)
    try:
        assert current_version(second) == len(MIGRATIONS)
        assert second.execute("SELECT name FROM domains").fetchall() == [("Physique",)]
    finally:
        second.close()


def test_migrations_run_once_in_order():
    connection = sqlite3.connect(":memory:")
    calls = []
    migrations = [lambda c: calls.append(1), lambda c: calls.append(2)]

    assert apply_migrations(connection, migrations) == 2
    assert apply_migrations(connection, migrations) == 2
    assert calls == [1, 2]
    connection.close()


def test_newer_database_is_refused():
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA user_version = 5")

    with pytest.raises(MigrationError):
        apply_migrations(connection, [lambda c: None])
    connection.close()


def test_tags_table_is_created_by_migration(tmp_path):
    connection = connect(AppConfig(data_dir=tmp_path))
    try:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert "tags" in tables
    finally:
        connection.close()


def test_project_tables_are_created_by_migration(tmp_path):
    connection = connect(AppConfig(data_dir=tmp_path))
    try:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert {"projects", "project_notes"} <= tables
    finally:
        connection.close()


def test_audit_events_table_is_created_by_migration(tmp_path):
    connection = connect(AppConfig(data_dir=tmp_path))
    try:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert "audit_events" in tables
    finally:
        connection.close()


def test_local_models_table_is_created_by_migration(tmp_path):
    connection = connect(AppConfig(data_dir=tmp_path))
    try:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert "local_models" in tables
    finally:
        connection.close()


def test_scientific_claims_table_is_created_by_migration(tmp_path):
    connection = connect(AppConfig(data_dir=tmp_path))
    try:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert "scientific_claims" in tables
    finally:
        connection.close()


def test_chat_tables_are_created_by_migration(tmp_path):
    connection = connect(AppConfig(data_dir=tmp_path))
    try:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert {"conversations", "chat_messages"} <= tables
    finally:
        connection.close()


def test_ingestion_tables_are_created_by_migration(tmp_path):
    connection = connect(AppConfig(data_dir=tmp_path))
    try:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert {"ingestion_queue", "document_chunks"} <= tables
    finally:
        connection.close()


def test_import_errors_table_is_created_by_migration(tmp_path):
    connection = connect(AppConfig(data_dir=tmp_path))
    try:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert "import_errors" in tables
    finally:
        connection.close()


def test_document_history_tables_are_created_by_migration(tmp_path):
    connection = connect(AppConfig(data_dir=tmp_path))
    try:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        assert {"document_versions", "document_history"} <= tables
    finally:
        connection.close()
