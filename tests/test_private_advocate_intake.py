import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PrivateAdvocateIntakeTests(unittest.TestCase):
    def test_application_api_is_private_and_consent_gated(self):
        main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        page = (ROOT / "static" / "advocate-network.html").read_text(encoding="utf-8")
        self.assertIn("CREATE TABLE IF NOT EXISTS advocate_applications", main)
        self.assertIn('@app.post("/api/advocate/applications")', main)
        self.assertIn('@app.get("/api/advocate/applications/me")', main)
        self.assertIn('@app.get("/api/advocate/applications/review")', main)
        self.assertIn('@app.post("/api/advocate/applications/{application_id}/review")', main)
        self.assertIn('body.get("consent") is not True', main)
        self.assertIn("BHARATLEGAL_VERIFICATION_ADMIN_EMAILS", main)
        self.assertIn("verification_method", main)
        self.assertIn("evidence_url", main)
        self.assertIn("A verification method and HTTPS evidence source are required", main)
        self.assertIn("ON CONFLICT(user_id) DO UPDATE", main)
        self.assertIn('id="advocateApplicationForm"', page)
        self.assertIn("consent:f.get('consent')==='on'", page)
        self.assertIn("credentials:'same-origin'", page)
        self.assertIn("Open private verification application", page)

    def test_no_public_directory_or_hiring_claims_are_added(self):
        page = (ROOT / "static" / "advocate-network.html").read_text(encoding="utf-8")
        self.assertIn("No public profile is created", page)
        self.assertIn("Not open for public listings or hiring yet", page)


if __name__ == "__main__":
    unittest.main()
