import unittest
from app.court_data.normalise import normalise_case, normalise_document

SOURCE = {
    "source_id": "bombay-hc",
    "source_record_id": "HC/123/2025",
    "source_url": "https://bombayhighcourt.gov.in/judgment/123",
    "reuse_permission": "permitted",
    "restriction_status": "unknown",
}

class CourtDataNormalisationTests(unittest.TestCase):
    def test_case_id_is_stable_and_source_scoped(self):
        record = {"court_name": "Bombay High Court", "jurisdiction": "Maharashtra"}
        first = normalise_case(record, SOURCE)
        second = normalise_case(record, dict(SOURCE))
        self.assertEqual(first["canonical_id"], second["canonical_id"])
        other_source = normalise_case(record, {**SOURCE, "source_id": "other-source"})
        self.assertNotEqual(first["canonical_id"], other_source["canonical_id"])

    def test_case_fields_are_preserved_without_inference(self):
        record = {
            "court_name": "Bombay High Court", "jurisdiction": "Maharashtra",
            "case_number": "  WP  123/2025 ", "case_year": 2025,
            "parties": [{"role": "petitioner", "name": "Example"}],
        }
        result = normalise_case(record, SOURCE)
        self.assertEqual(result["case_number"], "WP  123/2025")
        self.assertEqual(result["case_number_normalised"], "wp 123/2025")
        self.assertIsNone(result["cnr"])
        self.assertEqual(result["parties"][0]["name"], "Example")

    def test_missing_court_or_jurisdiction_fails(self):
        with self.assertRaises(ValueError):
            normalise_case({"court_name": "Bombay High Court"}, SOURCE)

    def test_invalid_parties_shape_fails(self):
        with self.assertRaises(ValueError):
            normalise_case({"court_name": "X", "jurisdiction": "Y", "parties": ["name"]}, SOURCE)

    def test_document_hashes_extracted_text(self):
        record = {"document_type": "Judgment", "title": "Sample", "text": "Judgment body"}
        result = normalise_document(record, SOURCE)
        self.assertEqual(result["document_type"], "judgment")
        self.assertEqual(result["extraction_status"], "complete")
        self.assertEqual(len(result["content_sha256"]), 64)

    def test_document_without_text_remains_pending(self):
        result = normalise_document({"document_type": "order"}, SOURCE)
        self.assertEqual(result["extraction_status"], "pending")
        self.assertIsNone(result["text"])

if __name__ == "__main__":
    unittest.main()
