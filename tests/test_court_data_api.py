import unittest

from fastapi import HTTPException
from starlette.requests import Request

from app.court_data.api import create_court_data_router


def request():
    return Request({"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
                    "method": "GET", "scheme": "https", "path": "/", "raw_path": b"/",
                    "query_string": b"", "headers": [], "client": ("test", 1),
                    "server": ("test", 443)})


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
        self.router = create_court_data_router(lambda: self.conn, lambda req: True)

    def endpoint(self, router, path):
        return next(route.endpoint for route in router.routes if route.path == path)

    def test_document_search_uses_read_only_approved_source_query(self):
        result = self.endpoint(self.router, "/api/court-data/documents/search")(request(), "judgment", 20)
        self.assertEqual(result["mode"], "verified_source_index")
        self.assertTrue(result["source_approval_checked"])
        self.assertEqual(result["official_data"], "source-dependent; verify the linked source")
        self.assertEqual(result["count"], 1)
        self.assertEqual(self.conn.calls[0][0], "SET TRANSACTION READ ONLY")
        self.assertIn("approval_expires_at >= CURRENT_DATE", self.conn.calls[1][0])
        self.assertTrue(self.conn.closed)

    def test_case_search_route_returns_approval_checked_label(self):
        result = self.endpoint(self.router, "/api/court-data/cases/search")(request(), "WP 101/2025", 10)
        self.assertEqual(result["mode"], "verified_source_index")
        self.assertTrue(result["source_approval_checked"])
        self.assertFalse(result["live_search"])

    def test_unauthorized_request_never_opens_database(self):
        router = create_court_data_router(lambda: self.conn, lambda req: False)
        endpoint = self.endpoint(router, "/api/court-data/cases/search")
        with self.assertRaises(HTTPException) as caught:
            endpoint(request(), "WP 101/2025", 10)
        self.assertEqual(caught.exception.status_code, 401)
        self.assertEqual(self.conn.calls, [])

    def test_missing_authorization_callback_is_rejected(self):
        with self.assertRaises(TypeError):
            create_court_data_router(lambda: self.conn, None)

    def test_database_failure_is_sanitized(self):
        class BrokenConnection(FakeConnection):
            def cursor(self):
                raise RuntimeError("postgres://secret-host/private-db")
        router = create_court_data_router(lambda: BrokenConnection(), lambda req: True)
        endpoint = self.endpoint(router, "/api/court-data/documents/search")
        with self.assertRaises(HTTPException) as caught:
            endpoint(request(), "judgment", 10)
        self.assertEqual(caught.exception.status_code, 503)
        self.assertNotIn("secret-host", str(caught.exception.detail))



    def test_coverage_endpoint_is_authenticated_and_read_only(self):
        class CoverageCursor(FakeCursor):
            description = [("source_id",), ("name",), ("jurisdiction",), ("approved",),
                           ("case_count",), ("document_count",), ("last_verified_at",), ("failed_job_count",)]
            def fetchall(self):
                return [("approved-source", "Sample Court", "Maharashtra", True, 4, 3,
                         "2026-12-02T10:00:00+00:00", 0)]
        class CoverageConnection(FakeConnection):
            def cursor(self): return CoverageCursor(self)
        conn = CoverageConnection()
        router = create_court_data_router(lambda: conn, lambda req: True)
        result = self.endpoint(router, "/api/court-data/coverage")(request())
        self.assertEqual(result["mode"], "indexed_coverage")
        self.assertEqual(result["approved_source_count"], 1)
        self.assertEqual(result["case_count"], 4)
        self.assertEqual(conn.calls[0][0], "SET TRANSACTION READ ONLY")
        self.assertTrue(conn.closed)

    def test_coverage_endpoint_rejects_unauthorized_request_before_database(self):
        router = create_court_data_router(lambda: self.conn, lambda req: False)
        with self.assertRaises(HTTPException) as caught:
            self.endpoint(router, "/api/court-data/coverage")(request())
        self.assertEqual(caught.exception.status_code, 401)
        self.assertEqual(self.conn.calls, [])

    def test_coverage_endpoint_sanitizes_database_errors(self):
        class BrokenConnection(FakeConnection):
            def cursor(self):
                raise RuntimeError("postgres://secret-host/private-db")
        router = create_court_data_router(lambda: BrokenConnection(), lambda req: True)
        with self.assertRaises(HTTPException) as caught:
            self.endpoint(router, "/api/court-data/coverage")(request())
        self.assertEqual(caught.exception.status_code, 503)
        self.assertNotIn("secret-host", str(caught.exception.detail))


if __name__ == "__main__":
    unittest.main()
