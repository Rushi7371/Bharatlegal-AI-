import unittest
from datetime import datetime, timezone

from app.court_data.repository import PostgresCourtDataRepository

class FakeCursor:
    def __init__(self, connection):
        self.connection = connection
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def execute(self, sql, params=None):
        self.connection.calls.append((sql, params))
    def fetchone(self):
        return self.connection.source_state

class FakeConnection:
    def __init__(self):
        self.calls = []
        self.source_state = (True, "permitted", "2099-12-31")
        self.committed = False
        self.rolled_back = False
        self.closed = False
    def cursor(self): return FakeCursor(self)
    def commit(self): self.committed = True
    def rollback(self): self.rolled_back = True
    def close(self): self.closed = True

class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.connection = FakeConnection()
        self.repo = PostgresCourtDataRepository(lambda: self.connection)
        self.source = {
            "source_id": "bombay-hc",
            "source_url": "https://bombayhighcourt.gov.in/judgment/1",
            "source_record_id": "1",
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "reuse_permission": "permitted",
            "restriction_status": "unknown",
        }
        self.catalog = {
            "source_id": "bombay-hc", "name": "Bombay High Court",
            "jurisdiction": "Maharashtra", "source_url": "https://bombayhighcourt.gov.in/",
            "access_method": "approved_api", "reuse_permission": "permitted", "enabled": True,
            "approval": {
                "reviewer": "Legal reviewer", "approved_at": "2026-01-01",
                "evidence_url": "https://example.gov.in/terms", "expires_at": "2099-12-31",
            },
        }
        self.case = {
            "canonical_id": "case_abc", "jurisdiction": "Maharashtra",
            "court_name": "Bombay High Court", "case_number": "WP 1/2025",
            "case_year": 2025, "cnr": None, "case_type": "WP", "status": "Pending",
            "filing_date": None, "parties": [], "advocates": [],
            "record_sha256": "a" * 64, "source": self.source,
        }

    def test_saves_case_transactionally(self):
        result = self.repo.save_case(self.case, source_catalog=self.catalog)
        self.assertEqual(result, "case_abc")
        self.assertTrue(self.connection.committed)
        self.assertFalse(self.connection.rolled_back)
        self.assertTrue(self.connection.closed)
        self.assertEqual(len(self.connection.calls), 2)

    def test_successful_case_ingestion_records_verification_time(self):
        self.repo.save_case(self.case, source_catalog=self.catalog)
        sql, params = self.connection.calls[1]
        self.assertIn("last_verified_at", sql)
        self.assertEqual(params[13], self.source["retrieved_at"])
        self.assertEqual(params[14], self.source["retrieved_at"])

    def test_database_suspension_blocks_stale_approved_registry(self):
        self.connection.source_state = (False, "review_required", "2099-12-31")
        with self.assertRaises(PermissionError):
            self.repo.save_case(self.case, source_catalog=self.catalog)
        self.assertTrue(self.connection.rolled_back)
        self.assertFalse(self.connection.committed)
        self.assertFalse(any("INSERT INTO court_cases" in sql for sql, _ in self.connection.calls))

    def test_database_expiry_blocks_ingestion(self):
        self.connection.source_state = (True, "permitted", "2000-01-01")
        with self.assertRaises(PermissionError):
            self.repo.save_case(self.case, source_catalog=self.catalog)
        self.assertTrue(self.connection.rolled_back)
        self.assertFalse(any("INSERT INTO court_cases" in sql for sql, _ in self.connection.calls))

    def test_unapproved_provenance_never_opens_database(self):
        opened = []
        repo = PostgresCourtDataRepository(lambda: opened.append(True))
        case = {**self.case, "source": {**self.source, "reuse_permission": "review_required"}}
        with self.assertRaises(PermissionError):
            repo.save_case(case, source_catalog=self.catalog)
        self.assertEqual(opened, [])

    def test_disabled_source_catalog_is_rejected(self):
        with self.assertRaises(PermissionError):
            self.repo.save_case(self.case, source_catalog={**self.catalog, "enabled": False})
        self.assertEqual(self.connection.calls, [])

    def test_missing_approval_evidence_is_rejected(self):
        catalog = {key: value for key, value in self.catalog.items() if key != "approval"}
        with self.assertRaises(PermissionError):
            self.repo.save_case(self.case, source_catalog=catalog)
        self.assertEqual(self.connection.calls, [])

    def test_expired_approval_evidence_is_rejected(self):
        approval = {**self.catalog["approval"], "expires_at": "2000-01-01"}
        with self.assertRaises(PermissionError):
            self.repo.save_case(self.case, source_catalog={**self.catalog, "approval": approval})
        self.assertEqual(self.connection.calls, [])

    def test_ingestion_does_not_write_or_refresh_source_approval(self):
        self.repo.save_case(self.case, source_catalog=self.catalog)
        sql = " ".join(statement for statement, _ in self.connection.calls)
        self.assertNotIn("INSERT INTO court_sources", sql)
        self.assertNotIn("enabled=TRUE", sql)
        self.assertIn("SELECT enabled, reuse_permission", sql)

    def test_non_https_approval_evidence_is_rejected(self):
        approval = {**self.catalog["approval"], "evidence_url": "http://example.gov.in/terms"}
        with self.assertRaises(PermissionError):
            self.repo.save_case(self.case, source_catalog={**self.catalog, "approval": approval})
        self.assertEqual(self.connection.calls, [])

    def test_source_catalog_must_match_provenance(self):
        with self.assertRaises(ValueError):
            self.repo.save_case(self.case, source_catalog={**self.catalog, "source_id": "other"})
        self.assertEqual(self.connection.calls, [])

if __name__ == "__main__":
    unittest.main()
