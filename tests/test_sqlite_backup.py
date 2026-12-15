import hashlib
import sqlite3
import tempfile
import unittest
from pathlib import Path

from scripts.sqlite_backup import (
    backup_database,
    restore_to_new_database,
    verify_database,
)


class SQLiteBackupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "live.sqlite3"
        self.backup = self.root / "backup.sqlite3"
        self.restored = self.root / "restore.sqlite3"
        with sqlite3.connect(self.source) as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("CREATE TABLE matters (id TEXT PRIMARY KEY, body TEXT NOT NULL)")
            conn.execute("INSERT INTO matters VALUES (?, ?)", ("matter-1", "committed WAL data"))

    def tearDown(self):
        self.temp.cleanup()

    def test_backup_includes_committed_wal_data_and_passes_integrity_check(self):
        # Keep the writer connection open so the committed row remains in WAL.
        writer = sqlite3.connect(self.source)
        try:
            writer.execute("INSERT INTO matters VALUES (?, ?)", ("matter-2", "second committed row"))
            writer.commit()
            result = backup_database(self.source, self.backup)
            self.assertEqual(result["integrity"], "ok")
            self.assertEqual(result["sha256"], hashlib.sha256(self.backup.read_bytes()).hexdigest())
            with sqlite3.connect(self.backup) as copy:
                rows = copy.execute("SELECT id, body FROM matters ORDER BY id").fetchall()
            self.assertEqual(rows, [
                ("matter-1", "committed WAL data"),
                ("matter-2", "second committed row"),
            ])
        finally:
            writer.close()

    def test_restore_creates_new_database_without_changing_backup(self):
        backup_database(self.source, self.backup)
        before = self.backup.read_bytes()
        result = restore_to_new_database(self.backup, self.restored)
        self.assertEqual(result["integrity"], "ok")
        self.assertEqual(self.backup.read_bytes(), before)
        with sqlite3.connect(self.restored) as restored:
            self.assertEqual(restored.execute("SELECT COUNT(*) FROM matters").fetchone()[0], 1)

    def test_backup_and_restore_refuse_to_overwrite_existing_files(self):
        backup_database(self.source, self.backup)
        with self.assertRaises(FileExistsError):
            backup_database(self.source, self.backup)
        with self.assertRaises(FileExistsError):
            restore_to_new_database(self.backup, self.source)

    def test_source_and_destination_must_be_different(self):
        with self.assertRaises(ValueError):
            backup_database(self.source, self.source)

    def test_corrupt_source_is_rejected_without_leaving_partial_destination(self):
        corrupt = self.root / "corrupt.sqlite3"
        corrupt.write_bytes(b"not a sqlite database")
        target = self.root / "should-not-exist.sqlite3"
        with self.assertRaises(sqlite3.DatabaseError):
            backup_database(corrupt, target)
        self.assertFalse(target.exists())
        self.assertEqual(list(self.root.glob(f".{target.name}.*.tmp")), [])

    def test_verify_reports_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            verify_database(self.root / "missing.sqlite3")


if __name__ == "__main__":
    unittest.main()
