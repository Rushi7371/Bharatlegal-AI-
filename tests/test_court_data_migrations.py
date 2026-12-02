import tempfile
import unittest
from pathlib import Path

from app.court_data.migrations import apply_schema

class FakeCursor:
    def __init__(self, connection):
        self.connection = connection
        self.result = None
    def execute(self, sql, params=None):
        self.connection.calls.append((sql, params))
        if sql.startswith("SELECT checksum"):
            self.result = self.connection.existing
    def fetchone(self):
        return self.result
    def close(self):
        self.connection.cursor_closed = True

class FakeConnection:
    def __init__(self, existing=None):
        self.existing = existing
        self.calls = []
        self.committed = False
        self.rolled_back = False
        self.cursor_closed = False
    def cursor(self):
        return FakeCursor(self)
    def commit(self):
        self.committed = True
    def rollback(self):
        self.rolled_back = True

class MigrationTests(unittest.TestCase):
    def schema_file(self, sql="CREATE TABLE sample (id INTEGER);"):
        tmp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".sql", delete=False)
        tmp.write(sql)
        tmp.close()
        self.addCleanup(Path(tmp.name).unlink, missing_ok=True)
        return Path(tmp.name)

    def test_applies_new_schema_and_records_checksum(self):
        conn = FakeConnection()
        result = apply_schema(conn, self.schema_file())
        self.assertEqual(result, "applied")
        self.assertTrue(conn.committed)
        self.assertFalse(conn.rolled_back)
        self.assertTrue(conn.cursor_closed)
        self.assertTrue(any("CREATE TABLE sample" in sql for sql, _ in conn.calls))

    def test_skips_schema_with_matching_checksum(self):
        import hashlib
        path = self.schema_file()
        checksum = hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()
        conn = FakeConnection(existing=(checksum,))
        result = apply_schema(conn, path)
        self.assertEqual(result, "already_applied")
        self.assertFalse(any("CREATE TABLE sample" in sql for sql, _ in conn.calls))

    def test_refuses_changed_applied_schema(self):
        conn = FakeConnection(existing=("0" * 64,))
        with self.assertRaises(RuntimeError):
            apply_schema(conn, self.schema_file())
        self.assertTrue(conn.rolled_back)

if __name__ == "__main__":
    unittest.main()
