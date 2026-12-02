import unittest
from app.court_data.provenance import canonical_json_hash, provenance_payload, assert_ingestion_allowed
from app.court_data.ingestion import ingest_authorised_record

class FakeConnector:
    source_id = "fixture-source"
    def fetch_record(self, source_record_id):
        return {"id": source_record_id, "title": "Sample public judgment"}

class CourtDataFoundationTests(unittest.TestCase):
    def test_hash_is_stable(self):
        self.assertEqual(canonical_json_hash({"b": 2, "a": 1}), canonical_json_hash({"a": 1, "b": 2}))

    def test_unknown_permission_is_blocked(self):
        source = provenance_payload(source_id="x", source_url="https://example.test", source_record_id="1", reuse_permission="review_required")
        with self.assertRaises(PermissionError):
            assert_ingestion_allowed(source)

    def test_restricted_record_is_blocked(self):
        source = provenance_payload(source_id="x", source_url="https://example.test", source_record_id="1", reuse_permission="permitted", restriction_status="sealed")
        with self.assertRaises(PermissionError):
            assert_ingestion_allowed(source)

    def test_authorised_fixture_ingestion_preserves_provenance(self):
        result = ingest_authorised_record(FakeConnector(), source_url="https://example.test/doc/1", source_record_id="1", reuse_permission="permitted")
        self.assertEqual(result["source"]["source_id"], "fixture-source")
        self.assertEqual(result["record"]["id"], "1")
        self.assertEqual(len(result["record_sha256"]), 64)

    def test_missing_connector_fails_closed(self):
        with self.assertRaises(RuntimeError):
            ingest_authorised_record(None, source_url="https://example.test", source_record_id="1", reuse_permission="permitted")

if __name__ == "__main__":
    unittest.main()
