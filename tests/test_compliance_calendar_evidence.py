import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ComplianceCalendarEvidenceTests(unittest.TestCase):
    def test_evidence_files_are_local_and_limited(self):
        page = (ROOT / "static" / "compliance-calendar.html").read_text()
        self.assertIn('id="eventFiles"', page)
        self.assertIn('multiple accept=".pdf,.png,.jpg,.jpeg,.webp,.doc,.docx"', page)
        self.assertIn("8*1024*1024", page)
        self.assertIn("chosen.length>5", page)
        self.assertIn("indexedDB.open(DB_NAME,1)", page)
        self.assertIn("dbPut({id:fid,eventId:id", page)
        self.assertIn("downloadEvidence(meta)", page)
        self.assertIn("removeEvidence(item.id,meta.id)", page)
        self.assertIn("await dbClear()", page)
        self.assertIn("not file contents", page)
        self.assertNotIn('fetch("/api/', page)

    def test_lawyer_marketplace_guardrails_are_documented(self):
        doc = (ROOT / "docs" / "AIMM_MSME_COMPLIANCE_DEMO.md").read_text()
        self.assertIn("Rule 36", doc)
        self.assertIn("paid-ranking", doc)
        self.assertIn("remain disabled", doc)
        self.assertIn("written opinion", doc)


if __name__ == "__main__":
    unittest.main()
