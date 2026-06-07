"""
Database Migrations
===================
Schema versioning and migration runner for SQLite.
"""

import logging
from database.connection import DatabaseConnection

logger = logging.getLogger("farzetki.database.migrations")

# Migration scripts — each entry is (version, description, sql)
MIGRATIONS: list[tuple[int, str, str]] = [
    (
        1,
        "Initial schema",
        """
        CREATE TABLE IF NOT EXISTS downloads (
            id TEXT PRIMARY KEY,
            url TEXT NOT NULL,
            title TEXT DEFAULT '',
            provider TEXT DEFAULT '',
            format TEXT DEFAULT 'mp4',
            quality TEXT DEFAULT 'best',
            status TEXT NOT NULL DEFAULT 'waiting',
            progress REAL DEFAULT 0,
            file_path TEXT DEFAULT '',
            file_size INTEGER DEFAULT 0,
            duration INTEGER DEFAULT 0,
            thumbnail_url TEXT DEFAULT '',
            error_message TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            started_at TEXT DEFAULT '',
            completed_at TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            download_id TEXT DEFAULT '',
            url TEXT NOT NULL,
            title TEXT DEFAULT '',
            format TEXT DEFAULT '',
            status TEXT NOT NULL,
            file_path TEXT DEFAULT '',
            file_size INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS schema_version (
            version INTEGER PRIMARY KEY,
            applied_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_downloads_status ON downloads(status);
        CREATE INDEX IF NOT EXISTS idx_history_created_at ON history(created_at);
        CREATE INDEX IF NOT EXISTS idx_history_status ON history(status);
        """,
    ),
]


def run_migrations(db: DatabaseConnection) -> None:
    """
    Run all pending migrations.

    Args:
        db: DatabaseConnection instance.
    """
    conn = db.get_connection()

    # Ensure schema_version table exists
    conn.execute("""
        CREATE TABLE IF NOT EXISTS schema_version (
            version INTEGER PRIMARY KEY,
            applied_at TEXT NOT NULL
        )
    """)
    conn.commit()

    # Get current version
    cursor = conn.execute("SELECT MAX(version) FROM schema_version")
    row = cursor.fetchone()
    current_version = row[0] if row and row[0] else 0

    logger.info("Current schema version: %d", current_version)

    # Apply pending migrations
    for version, description, sql in MIGRATIONS:
        if version > current_version:
            logger.info("Applying migration v%d: %s", version, description)
            try:
                conn.executescript(sql)
                conn.execute(
                    "INSERT INTO schema_version (version, applied_at) VALUES (?, datetime('now'))",
                    (version,),
                )
                conn.commit()
                logger.info("Migration v%d applied successfully", version)
            except Exception as e:
                logger.error("Migration v%d failed: %s", version, e)
                raise

    logger.info("All migrations complete. Schema version: %d", MIGRATIONS[-1][0] if MIGRATIONS else 0)
