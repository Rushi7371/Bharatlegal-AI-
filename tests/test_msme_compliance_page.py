import unittest
from pathlib import Path


class MSMECompliancePageContractTests(unittest.TestCase):
    def test_workspace_has_separate_optional_msmE_entry(self):
        page = (Path(__file__).resolve().parents[1] / "static" / "workspace.html").read_text()
        self.assertIn('href="/msme-compliance"', page)
        self.assertIn('MSME compliance', page)

    def test_demo_page_has_simple_business_profile_and_consent_notice(self):
        page = (Path(__file__).resolve().parents[1] / "static" / "msme-compliance.html").read_text()
        for marker in ('id="district"', 'id="businessType"', 'id="activity"',
                       'id="generate"', 'Guest mode', 'No external AI processing',
                       '/api/msme-compliance/issue-map', 'id="copy"', 'id="print"'):
            self.assertIn(marker, page)
        self.assertIn('credentials:"same-origin"', page)
        self.assertNotIn('/api/msme-compliance/assessment', page)


if __name__ == "__main__":
    unittest.main()
