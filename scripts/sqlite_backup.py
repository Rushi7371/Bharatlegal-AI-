#!/usr/bin/env python3
"""Create, verify, or restore an SQLite database without overwriting existing files.

Backups use SQLite's online backup API, so committed data in WAL mode is included.
Restore always targets a new path; this tool never replaces a live database.
"""
from __future__ import annotations

import argparse
import hashlib
from contextlib import closing
import hashlib
import os
import sqlite3
import tempfile
from pathlib import Path
from urllib.parse import quote


def _readonly_connection(path: Path) -> sqlite3.Connection:
    uri = "file:" + quote(str(path.resolve()), safe="/:") + "?mode=ro"
    return sqlite3.connect(uri, uri=True, timeout=30)


def _integrity_check(conn: sqlite3.Connection) -> None:
    rows = conn.execute("PRAGMA integrity_check").fetchall()
    if rows != [("ok",)]:
        detail = "; ".join(str(row[0]) for row in rows[:10])
        raise RuntimeError(f"SQLite integrity_check failed: {detail}")


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_database(path: str | Path) -> dict[str, object]:
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(f"Database file does not exist: {source}")
    with closing(_readonly_connection(source)) as conn:
        _integrity_check(conn)
        page_count = conn.execute("PRAGMA page_count").fetchone()[0]
        page_size = conn.execute("PRAGMA page_size").fetchone()[0]
    return {"path": str(source), "integrity": "ok", "page_count": page_count,
            "size_bytes": page_count * page_size, "sha256": _sha256_file(source)}


def _copy_sqlite_atomically(source: Path, destination: Path) -> dict[str, object]:
    source = source.resolve(strict=True)
    destination = destination.resolve()
    if source == destination:
        raise ValueError("Source and destination must be different files.")
    if destination.exists():
        raise FileExistsError(f"Refusing to overwrite existing destination: {destination}")
    if not destination.parent.is_dir():
        raise FileNotFoundError(f"Destination directory does not exist: {destination.parent}")

    fd, temp_name = tempfile.mkstemp(
        prefix=f".{destination.name}.", suffix=".tmp", dir=str(destination.parent)
    )
    os.close(fd)
    temporary = Path(temp_name)
    try:
        os.chmod(temporary, 0o600)
        with closing(_readonly_connection(source)) as source_conn:
            _integrity_check(source_conn)
            with closing(sqlite3.connect(str(temporary), timeout=30)) as destination_conn:
                source_conn.backup(destination_conn, pages=256, sleep=0.05)
                _integrity_check(destination_conn)
                destination_conn.commit()
        with temporary.open("rb") as handle:
            os.fsync(handle.fileno())
        # A hard link gives create-if-absent semantics even if another process
        # creates the destination after the initial existence check.
        os.link(temporary, destination)
        temporary.unlink()
        return verify_database(destination)
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def backup_database(source_path: str | Path, destination_path: str | Path) -> dict[str, object]:
    """Create a consistent, integrity-checked backup; never overwrite a prior backup."""
    return _copy_sqlite_atomically(Path(source_path), Path(destination_path))


def restore_to_new_database(backup_path: str | Path, destination_path: str | Path) -> dict[str, object]:
    """Restore into a new file only. The source backup and any live DB remain untouched."""
    return _copy_sqlite_atomically(Path(backup_path), Path(destination_path))


def _main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    backup = sub.add_parser("backup", help="create an online SQLite backup")
    backup.add_argument("source")
    backup.add_argument("destination")
    verify = sub.add_parser("verify", help="run SQLite integrity_check")
    verify.add_argument("database")
    restore = sub.add_parser("restore", help="restore backup to a new, non-existing file")
    restore.add_argument("backup")
    restore.add_argument("destination")
    args = parser.parse_args()

    if args.command == "backup":
        result = backup_database(args.source, args.destination)
    elif args.command == "verify":
        result = verify_database(args.database)
    else:
        result = restore_to_new_database(args.backup, args.destination)
    for key, value in result.items():
        print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
