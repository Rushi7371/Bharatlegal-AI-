import unittest
from unittest.mock import patch
from starlette.requests import Request
from fastapi import HTTPException

from app.main import MSMEComplianceRequest, msme_compliance_assessment, msme_compliance_issue_map


def request():
    return Request({
        "type": "http", "method": "POST", "path": "/api/msme-compliance/assessment",
        "headers": [], "query_string": b"", "server": ("test", 80),
        "client": ("127.0.0.1", 80), "scheme": "https",
    })


class MSMEComplianceAssessmentTests(unittest.TestCase):
    def setUp(self):
        self.body = MSMEComplianceRequest(
            district="Pune",
            business_type="Manufacturing / factory",
            workforce="10–19 workers",
            business_activity="We manufacture metal components in a small workshop.",
            concerns="Factory and worker compliance",
            language="English",
        )

    def test_guest_issue_map_requires_no_login_or_ai_consent(self):
        with patch("app.main._require_privacy_consent") as consent, \
             patch("app.main.ask_model") as model:
            result = msme_compliance_issue_map(self.body)
        self.assertEqual(result["district"], "Pune")
        self.assertTrue(result["issues"])
        self.assertTrue(result["source_registry"])
        consent.assert_not_called()
        model.assert_not_called()

    def test_assessment_requires_ai_processing_consent_before_model_call(self):
        with patch("app.main._require_privacy_consent", side_effect=HTTPException(403, "consent required")) as consent, \
             patch("app.main.ask_model") as model:
            with self.assertRaises(HTTPException) as caught:
                msme_compliance_assessment(self.body, request())
        self.assertEqual(caught.exception.status_code, 403)
        consent.assert_called_once()
        model.assert_not_called()

    def test_assessment_returns_preliminary_issue_map_and_does_not_claim_live_checks(self):
        sample = "Potential compliance areas to assess\n1. Labour records — applicability depends on facts. " * 8
        with patch("app.main._require_privacy_consent", return_value={"id": "u1"}), \
             patch("app.main.ask_model", return_value=sample) as model:
            result = msme_compliance_assessment(self.body, request())
        self.assertEqual(result["district"], "Pune")
        self.assertEqual(result["status"].startswith("AI-generated preliminary"), True)
        self.assertIn("not saved", result["data_handling"])
        prompt = model.call_args.args[0]
        self.assertIn("Do not claim that BharatLegal AI has connected to a live government database", prompt)
        self.assertIn("Do not invent statutes", prompt)

    def test_invalid_district_is_rejected_before_model_call(self):
        body = self.body.model_copy(update={"district": "Unknown District"})
        with patch("app.main._require_privacy_consent", return_value={"id": "u1"}), \
             patch("app.main.ask_model") as model:
            with self.assertRaises(HTTPException) as caught:
                msme_compliance_assessment(body, request())
        self.assertEqual(caught.exception.status_code, 422)
        model.assert_not_called()

    def test_invalid_language_is_rejected(self):
        body = self.body.model_copy(update={"language": "Gujarati"})
        with patch("app.main._require_privacy_consent", return_value={"id": "u1"}), \
             patch("app.main.ask_model") as model:
            with self.assertRaises(HTTPException) as caught:
                msme_compliance_assessment(body, request())
        self.assertEqual(caught.exception.status_code, 422)
        model.assert_not_called()


if __name__ == "__main__":
    unittest.main()
