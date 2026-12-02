import unittest

from app.court_data.search import CASE_SEARCH_SQL, DOCUMENT_SEARCH_SQL, search_cases


class FakeCursor:
    description = [("canonical_id",), ("case_number",), ("source_id",)]
    def __init__(self, connection):
        self.connection = connection
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def execute(self, sql, params=None):
        self.connection.calls.append((sql, params))
    def fetchall(self):
        return [("case_1", "WP 101/2025", "approved-source")]


class FakeConnection:
    def __init__(self):
        self.calls = []
        self.closed = False
    def cursor(self): return FakeCursor(self)
    def close(self): self.closed = True


class ApprovedSearchTests(unittest.TestCase):
    def test_case_search_is_read_only_and_parameterized(self):
        conn = FakeConnection()
        result = search_cases(lambda: conn, "  WP   101/2025  ", limit=500)
        self.assertEqual(result[0]["case_number"], "WP 101/2025")
        self.assertEqual(conn.calls[0][0], "SET TRANSACTION READ ONLY")
        sql, params = conn.calls[1]
        self.assertIn("JOIN court_sources", sql)
        self.assertIn("approval_expires_at >= CURRENT_DATE", sql)
        self.assertIn("approval_evidence_url LIKE 'https://%'", sql)
        self.assertEqual(params["case_number_normalised"], "wp 101/2025")
        self.assertEqual(params["limit"], 100)
        self.assertTrue(conn.closed)

    def test_document_search_excludes_unapproved_and_restricted_records(self):
        self.assertIn("s.enabled = TRUE", DOCUMENT_SEARCH_SQL)
        self.assertIn("d.reuse_permission = 'permitted'", DOCUMENT_SEARCH_SQL)
        self.assertIn("'sealed', 'restricted', 'protected'", DOCUMENT_SEARCH_SQL)

    def test_blank_query_does_not_open_database(self):
        opened = []
        with self.assertRaises(ValueError):
            search_cases(lambda: opened.append(True), "  ")
        self.assertEqual(opened, [])

    def test_invalid_limit_does_not_open_database(self):
        opened = []
        with self.assertRaises(ValueError):
            search_cases(lambda: opened.append(True), "WP 1/2025", limit=True)
        self.assertEqual(opened, [])

    def test_database_connection_closes_on_query_failure(self):
        class BrokenCursor(FakeCursor):
            def execute(self, sql, params=None):
                if params is not None:
                    raise RuntimeError("database unavailable")
        class BrokenConnection(FakeConnection):
            def cursor(self): return BrokenCursor(self)
        conn = BrokenConnection()
        with self.assertRaises(RuntimeError):
            search_cases(lambda: conn, "WP 1/2025")
        self.assertTrue(conn.closed)


if __name__ == "__main__":
    unittest.main()
