import unittest
from app.court_data.coverage import COVERAGE_SQL, get_coverage_summary


class Cursor:
    description = None
    def __init__(self, conn): self.conn = conn
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def execute(self, sql): self.conn.calls.append(sql)
    def fetchall(self): return self.conn.rows


class Connection:
    def __init__(self, rows):
        self.rows = rows
        self.calls = []
        self.closed = False
    def cursor(self): return Cursor(self)
    def close(self): self.closed = True


class CoverageTests(unittest.TestCase):
    def test_coverage_is_read_only_and_summarises_approved_sources(self):
        conn = Connection([
            {"source_id": "hc", "name": "High Court", "jurisdiction": "Maharashtra",
             "approved": True, "case_count": 12, "document_count": 8,
             "last_verified_at": "2026-12-02T10:00:00+00:00", "failed_job_count": 1},
            {"source_id": "ecourts", "name": "eCourts", "jurisdiction": "India",
             "approved": False, "case_count": 99, "document_count": 88,
             "last_verified_at": "2026-12-02T10:00:00+00:00", "failed_job_count": 4},
        ])
        result = get_coverage_summary(lambda: conn)
        self.assertEqual(conn.calls[0], "SET TRANSACTION READ ONLY")
        self.assertIn("approval_expires_at >= CURRENT_DATE", conn.calls[1])
        self.assertTrue(conn.closed)
        self.assertEqual(result["approved_source_count"], 1)
        self.assertEqual(result["not_approved_source_count"], 1)
        self.assertEqual(result["case_count"], 12)
        self.assertEqual(result["document_count"], 8)
        self.assertEqual(result["failed_job_count"], 1)
        self.assertEqual(result["sources"][1]["case_count"], 0)
        self.assertIsNone(result["sources"][1]["last_verified_at"])

    def test_empty_database_returns_zero_counts(self):
        result = get_coverage_summary(lambda: Connection([]))
        self.assertEqual(result["source_count"], 0)
        self.assertEqual(result["case_count"], 0)
        self.assertEqual(result["document_count"], 0)

    def test_connection_factory_must_be_callable(self):
        with self.assertRaises(TypeError):
            get_coverage_summary(None)

    def test_query_uses_source_scoped_counts_and_excludes_restricted_docs(self):
        self.assertIn("COUNT(DISTINCT c.canonical_id)", COVERAGE_SQL)
        self.assertIn("d.restriction_status NOT IN ('sealed', 'restricted', 'protected')", COVERAGE_SQL)
        self.assertIn("LEFT JOIN court_ingestion_jobs", COVERAGE_SQL)


if __name__ == "__main__":
    unittest.main()
