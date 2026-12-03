"""Fail-closed configuration checks for the isolated court-data database.

This module does not connect, create infrastructure, or run migrations. It is
safe to use in deployment diagnostics before PostgreSQL is provisioned.
"""
from __future__ import annotations

import os
from typing import Mapping
from urllib.parse import unquote, urlparse


def validate_court_data_database_config(
    environ: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Validate a dedicated PostgreSQL DSN without returning credentials."""
    env = os.environ if environ is None else environ
    dsn = (env.get("COURT_DATA_DATABASE_URL") or "").strip()
    if not dsn:
        raise RuntimeError("COURT_DATA_DATABASE_URL is not configured.")

    parsed = urlparse(dsn)
    if parsed.scheme not in {"postgres", "postgresql"}:
        raise RuntimeError("Court-data storage must use a dedicated PostgreSQL database.")
    if not parsed.hostname or not parsed.path.strip("/"):
        raise RuntimeError("Court-data PostgreSQL URL must include a host and database name.")

    # A generic application DSN must never be silently reused for court data.
    for key in ("DATABASE_URL", "BHARATLEGAL_DATABASE_URL"):
        application_dsn = (env.get(key) or "").strip()
        if application_dsn and dsn == application_dsn:
            raise RuntimeError(
                "Court-data database URL must be separate from the application database URL."
            )

    return {
        "configured": "true",
        "driver": "postgresql",
        "host": parsed.hostname,
        "database": unquote(parsed.path.lstrip("/")),
        "credentials_present": "true" if parsed.username or parsed.password else "false",
    }
