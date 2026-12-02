"""Transactional, forward-only migrations preserving existing analytical records."""

from sqlalchemy import text

MIGRATIONS = {
    1: [
        "CREATE INDEX IF NOT EXISTS ix_artifacts_run_name ON artifacts(run_id,name,version)",
        "CREATE INDEX IF NOT EXISTS ix_audit_run_kind ON audit(run_id,kind)",
    ],
    2: [
        "CREATE TABLE IF NOT EXISTS jobs (run_id TEXT PRIMARY KEY REFERENCES records(id), token TEXT NOT NULL, owner_pid INTEGER NOT NULL, child_pid INTEGER, deadline REAL NOT NULL, status TEXT NOT NULL)",
        "CREATE TABLE IF NOT EXISTS operation_checkpoints (run_id TEXT NOT NULL REFERENCES records(id), name TEXT NOT NULL, artifact_id TEXT REFERENCES artifacts(id), state TEXT NOT NULL, updated_at REAL NOT NULL, PRIMARY KEY(run_id,name))",
    ],
}


def migrate(engine) -> int:
    with engine.connect() as conn:
        conn.exec_driver_sql("BEGIN IMMEDIATE")
        try:
            conn.exec_driver_sql(
                "CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
            )
            versions = set(conn.scalars(text("SELECT version FROM schema_migrations")))
            if versions and max(versions) > max(MIGRATIONS):
                raise RuntimeError(
                    "Database was created by a newer application; refusing downgrade"
                )
            for version, statements in sorted(MIGRATIONS.items()):
                if version in versions:
                    continue
                for statement in statements:
                    conn.exec_driver_sql(statement)
                conn.execute(
                    text("INSERT INTO schema_migrations(version) VALUES (:version)"),
                    {"version": version},
                )
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
    return max(MIGRATIONS)
