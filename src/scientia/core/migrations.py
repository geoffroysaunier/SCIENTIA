import sqlite3
from collections.abc import Callable, Sequence

Migration = Callable[[sqlite3.Connection], None]


class MigrationError(RuntimeError):
    pass


def current_version(connection: sqlite3.Connection) -> int:
    return int(connection.execute("PRAGMA user_version").fetchone()[0])


def apply_migrations(
    connection: sqlite3.Connection,
    migrations: Sequence[Migration],
) -> int:
    version = current_version(connection)

    if version > len(migrations):
        raise MigrationError(
            f"Base en version {version}, plus récente que ce programme "
            f"(version {len(migrations)})."
        )

    for number in range(version + 1, len(migrations) + 1):
        migrations[number - 1](connection)
        connection.execute(f"PRAGMA user_version = {number}")
        connection.commit()

    return current_version(connection)
