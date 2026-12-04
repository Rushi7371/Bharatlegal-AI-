import unittest

from app.msme_compliance import AS_OF, SOURCES, build_issue_map


class MSMEComplianceIssueMapTests(unittest.TestCase):
    def test_source_register_contains_official_sources_and_review_date(self):
        self.assertEqual(AS_OF, "2026-12-04")
        ids = {source["id"] for source in SOURCES}
        self.assertTrue({"LABOUR_MINISTRY_CODES", "DISH_MAHARASHTRA", "MPCB_CONSENT",
                         "UDYAM_CLASSIFICATION", "GST_CBIC"}.issubset(ids))
        self.assertTrue(all(source["url"].startswith("https://") for source in SOURCES))
        self.assertTrue(all(source["checked_on"] == AS_OF for source in SOURCES))

    def test_manufacturing_and_effluent_description_flags_factory_and_mpcb_review(self):
        result = build_issue_map({
            "business_type": "Manufacturing / factory",
            "workforce": "10–19 workers",
            "business_activity": "We run a metal fabrication workshop with a boiler and discharge wastewater.",
            "concerns": "",
        })
        by_id = {item["id"]: item for item in result["issues"]}
        self.assertIn("industrial_safety_review", by_id)
        self.assertIn("environmental_consent_review", by_id)
        self.assertIn("DISH_MAHARASHTRA", by_id["industrial_safety_review"]["source_ids"])
        self.assertIn("MPCB_CONSENT", by_id["environmental_consent_review"]["source_ids"])

    def test_workforce_flags_employment_review(self):
        result = build_issue_map({
            "business_type": "IT / professional services",
            "workforce": "1–9 workers",
            "business_activity": "We provide software services to domestic clients.",
            "concerns": "",
        })
        ids = {item["id"] for item in result["issues"]}
        self.assertIn("employment_labour_review", ids)
        self.assertNotIn("industrial_safety_review", ids)

    def test_no_assessment_claims_compliance_or_live_portal_verification(self):
        result = build_issue_map({
            "business_type": "Retail / wholesale trade",
            "workforce": "Not specified",
            "business_activity": "We sell packaged household goods from a shop.",
            "concerns": "",
        })
        self.assertIn("not a determination", result["method"])
        self.assertTrue(any("No live government portal" in item for item in result["limitations"]))
        self.assertTrue(all("status" in item and "source_ids" in item for item in result["issues"]))


if __name__ == "__main__":
    unittest.main()
