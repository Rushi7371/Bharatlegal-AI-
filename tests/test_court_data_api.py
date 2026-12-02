import unittest

from app.court_data.api import create_court_data_router


class FakeCursor:
    description = [("canonical_id",), ("title",), ("source_id",), ("source_url",)]
    def __init__(self, conn): self.conn = conn
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def execute(self, sql, params=None): self.conn.calls.append((sql, params))
    def fetchall(self): return [("doc_1", "Judgment title", "approved-source", "https://court.example/doc/1")]


class FakeConnection:
    def __init__(self): self.calls = []; self.closed = False
    def cursor(self): return FakeCursor(self)
    def close(self): self.closed = True


class CourtDataApiTests(unittest.TestCase):
    def setUp(self):
        self.conn = FakeConnection()
        self.router = create_court_data_router(lambda: self.conn)

    def endpoint(self, path):
        return next(route.endpoint for route in self.router.routes if route.path == path)

    def test_document_search_uses_read_only_approved_source_query(self):
        result = self.endpoint("/api/court-data/documents/search")("judgment", 20)
        self.assertEqual(result["mode"], "verified_source_index")
        self.assertTrue(result["source_approval_checked"])
        self.assertEqual(result["official_data"], "source-dependent; verify the linked source")
        self.assertEqual(result["count"], 1)
        self.assertEqual(self.conn.calls[0][0], "SET TRANSACTION READ ONLY")
        self.assertIn("approval_expires_at >= CURRENT_DATE", self.conn.calls[1][0])
        self.assertTrue(self.conn.closed)

    def test_case_search_route_returns_approval_checked_label(self):
        result = self.endpoint("/api/court-data/cases/search")("WP 101/2025", 10)
        self.assertEqual(result["mode"], "verified_source_index")
        self.assertTrue(result["source_approval_checked"])
        self.assertFalse(result["live_search"])

    def test_database_failure_is_sanitized(self):
        class BrokenConnection(FakeConnection):
            def cursor(self):
                raise RuntimeError("postgres://secret-host/private-db")
        router = create_court_data_router(lambda: BrokenConnection())
        endpoint = next(route.endpoint for route in router.routes if route.path.endswith("/documents/search"))
        from fastapi import HTTPException
        with self.assertRaises(HTTPException) as caught:
            endpoint("judgment", 10)
        self.assertEqual(caught.exception.status_code, 503)
        self.assertNotIn("secret-host", str(caught.exception.detail))


if __name__ == "__main__":
    unittest.main()
