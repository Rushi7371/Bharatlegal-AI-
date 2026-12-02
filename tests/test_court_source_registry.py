import unittest
from scripts.validate_court_source_registry import validate_registry

class RegistryValidationTests(unittest.TestCase):
    def source(self, **overrides):
        item = {
            "id": "sample", "name": "Sample Court", "jurisdiction": "India",
            "url": "https://example.gov.in/", "records": ["judgments"],
            "access_method": "official_api", "reuse_permission": "review_required",
            "enabled": False, "priority": 1,
        }
        item.update(overrides)
        return item

    def test_disabled_review_required_source_is_valid(self):
        self.assertEqual(validate_registry({"sources": [self.source()]}), [])

    def test_enabled_source_requires_permitted_permission_and_evidence(self):
        errors = validate_registry({"sources": [self.source(enabled=True)]})
        self.assertTrue(any("without permitted reuse permission" in e for e in errors))
        self.assertTrue(any("without complete approval evidence" in e for e in errors))

    def test_approved_enabled_source_is_valid(self):
        approval = {
            "reviewer": "Legal reviewer",
            "approved_at": "2026-12-02",
            "evidence_url": "https://example.gov.in/terms",
            "expires_at": "2027-12-02",
        }
        item = self.source(enabled=True, reuse_permission="permitted", approval=approval)
        self.assertEqual(validate_registry({"sources": [item]}), [])

    def test_duplicate_ids_are_rejected(self):
        errors = validate_registry({"sources": [self.source(), self.source()]})
        self.assertTrue(any("Duplicate source id" in e for e in errors))

    def test_non_https_source_is_rejected(self):
        errors = validate_registry({"sources": [self.source(url="http://example.gov.in/")]})
        self.assertTrue(any("HTTPS" in e for e in errors))

if __name__ == "__main__":
    unittest.main()
