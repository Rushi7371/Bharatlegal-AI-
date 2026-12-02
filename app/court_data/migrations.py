"""Explicit, checksum-tracked schema bootstrap for the court-data database.

Run only against a dedicated PostgreSQL database after backup and environment review.
This does not run automatically during application startup.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any


def apply_schema(connection: Any, schema_path: str | Path) -> str:
    path = Path(schema_path)
    schema_sql = path.read_text(encoding="utf-8")
    checksum = hashlib.sha256(schema_sql.encode("utf-8")).hexdigest()
    cursor = connection.cursor()
    try:
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS court_schema_migrations (
                migration_name TEXT PRIMARY KEY,
                checksum CHAR(64) NOT NULL,
                applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )"""
        )
        cursor.execute(
            "SELECT checksum FROM court_schema_migrations WHERE migration_name = %s",
            (path.name,),
        )
        row = cursor.fetchone()
        if row:
            if row[0].strip() != checksum:
                raise RuntimeError(
                    "Applied schema checksum differs. Create a new migration; do not rewrite history."
                )
            connection.commit()
            return "already_applied"
        # Execute statements individually for compatibility with DB-API drivers
        # that reject multi-statement execute() calls. This schema contains no
        # procedural blocks or semicolons inside quoted literals.
        statements = [statement.strip() for statement in schema_sql.split(";") if statement.strip()]
        for statement in statements:
            cursor.execute(statement)
        # One transaction: any DDL error rolls back the schema and migration marker.
        cursor.execute(
            "INSERT INTO court_schema_migrations (migration_name, checksum) VALUES (%s, %s)",
            (path.name, checksum),
        )
        connection.commit()
        return "applied"
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
