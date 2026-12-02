import json
import tempfile
import unittest
from pathlib import Path

from app.court_data.source_registry import source_catalog_from_registry

class SourceRegistryLoaderTests(unittest.TestCase):
    def write_registry(self, source):
        tmp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".json", delete=False)
        json.dump({"sources": [source]}, tmp)
        tmp.close()
        self.addCleanup(Path(tmp.name).unlink, missing_ok=True)
        return tmp.name

    def valid_source(self):
        return {
            "id": "bombay-hc", "name": "Bombay High Court",
            "jurisdiction": "Maharashtra", "url": "https://bombayhighcourt.gov.in/",
            "access_method": "approved_api", "reuse_permission": "permitted",
            "enabled": True,
            "approval": {
                "reviewer": "Legal reviewer", "approved_at": "2026-01-01",
                "evidence_url": "https://bombayhighcourt.gov.in/terms",
                "expires_at": "2099-12-31",
            },
        }

    def test_maps_registry_url_to_database_source_url(self):
        path = self.write_registry(self.valid_source())
        result = source_catalog_from_registry(path, "bombay-hc")
        self.assertEqual(result["source_url"], "https://bombayhighcourt.gov.in/")
        self.assertTrue(result["enabled"])

    def test_disabled_source_is_rejected(self):
        source = {**self.valid_source(), "enabled": False}
        with self.assertRaises(PermissionError):
            source_catalog_from_registry(self.write_registry(source), "bombay-hc")

    def test_missing_approval_evidence_is_rejected(self):
        source = {**self.valid_source()}
        source.pop("approval")
        with self.assertRaises(PermissionError):
            source_catalog_from_registry(self.write_registry(source), "bombay-hc")

    def test_expired_approval_is_rejected(self):
        approval = {**self.valid_source()["approval"], "expires_at": "2000-01-01"}
        source = {**self.valid_source(), "approval": approval}
        with self.assertRaises(PermissionError):
            source_catalog_from_registry(self.write_registry(source), "bombay-hc")

    def test_duplicate_source_ids_are_rejected(self):
        source = self.valid_source()
        path = self.write_registry(source)
        data = {"sources": [source, source]}
        Path(path).write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaises(LookupError):
            source_catalog_from_registry(path, "bombay-hc")

if __name__ == "__main__":
    unittest.main()
