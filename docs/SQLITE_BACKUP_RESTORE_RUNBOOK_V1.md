# SQLite Backup and Restore Runbook

**Status:** operator utility and automated tests on the development branch; not a production backup schedule or verified production restore.

## Scope and safety

`scripts/sqlite_backup.py` uses Python's SQLite online backup API. This is important when the source database uses WAL mode: committed transactions are copied consistently without manually copying the main database file while ignoring its WAL state.

The utility provides three commands:

- `backup SOURCE DESTINATION`: integrity-checks the source, creates a consistent backup, integrity-checks the result, and creates the destination atomically.
- `verify DATABASE`: runs SQLite `PRAGMA integrity_check` and reports page count and database size.
- `restore BACKUP NEW_DATABASE_PATH`: restores into a new file and verifies it. It never replaces an existing database.

The utility refuses to overwrite an existing destination, requires the destination directory to exist, creates temporary files with owner-only permissions where supported, and removes incomplete temporary files on failure. Verification also reports a SHA-256 checksum so an operator can record and later compare the backup artifact's identity. Keep backup files in an access-controlled location.

## Example operator workflow

Run only from an approved host with the correct database path and sufficient disk space:

```bash
python scripts/sqlite_backup.py verify /app/data/bharatlegal.sqlite3
python scripts/sqlite_backup.py backup /app/data/bharatlegal.sqlite3 /secure-backups/bharatlegal-YYYYMMDD-HHMMSS.sqlite3
python scripts/sqlite_backup.py verify /secure-backups/bharatlegal-YYYYMMDD-HHMMSS.sqlite3
python scripts/sqlite_backup.py restore /secure-backups/bharatlegal-YYYYMMDD-HHMMSS.sqlite3 /restore-test/bharatlegal-restore.sqlite3
python scripts/sqlite_backup.py verify /restore-test/bharatlegal-restore.sqlite3
```

Use a unique destination name for each backup. The example paths are illustrative; do not execute them against production without an approved change and a maintenance/backup window. The restore destination must be a new, separate path. Do not point it at the live database path.

## Restore acceptance checks

A successful `integrity_check` establishes SQLite structural consistency, not application-level correctness. A real restore drill must additionally:

1. Run in an isolated staging environment with no production traffic.
2. Use the exact application version and compatible schema/migrations.
3. Confirm expected tables, indexes, triggers and schema version.
4. Reconcile record counts and representative account/matter/document metadata against a trusted backup manifest.
5. Confirm encrypted document retrieval using the separately backed-up document-encryption key, without printing or exposing key material.
6. Confirm session, consent, audit and legal-hold records remain internally consistent.
7. Record the backup timestamp, source commit, file size, reported SHA-256 checksum, restore duration, verification results and operator approval.
8. Securely dispose of temporary restore copies under the approved retention policy.

## What this utility does not do

- It does not schedule backups, upload them off-site, encrypt backup files, rotate retention, alert on failures or prove a disaster-recovery objective.
- It does not back up Railway configuration, environment secrets, encryption keys, external provider data or files stored outside the SQLite database.
- It does not modify a live database or Railway volume.
- It does not provide point-in-time recovery beyond the consistent snapshot created by SQLite's backup API.
- An SQLite integrity check is not a substitute for an application-level restore rehearsal.

Before production adoption, approve an encrypted off-site destination, key custody and recovery, retention and deletion rules, monitoring, RPO/RTO targets, and a documented operator/rollback procedure. Never store a document-encryption key beside its encrypted database backup.
