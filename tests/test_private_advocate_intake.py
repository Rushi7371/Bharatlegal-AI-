import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PrivateAdvocateIntakeTests(unittest.TestCase):
    def test_application_api_is_private_and_consent_gated(self):
        main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        page = (ROOT / "static" / "advocate-application.html").read_text(encoding="utf-8")
        self.assertIn("CREATE TABLE IF NOT EXISTS advocate_applications", main)
        self.assertIn('@app.post("/api/advocate/applications")', main)
        self.assertIn('@app.get("/api/advocate/applications/me")', main)
        self.assertIn('@app.get("/api/advocate/applications/review")', main)
        self.assertIn('@app.post("/api/advocate/applications/{application_id}/review")', main)
        self.assertIn('@app.get("/advocate-application")', main)
        self.assertIn('body.get("consent") is not True', main)
        self.assertIn("BHARATLEGAL_VERIFICATION_ADMIN_USER_IDS", main)
        self.assertIn("user.get(\"id\") in allowed_ids", main)
        self.assertNotIn("BHARATLEGAL_VERIFICATION_ADMIN_EMAILS", main)
        self.assertIn("verification_method", main)
        self.assertIn("evidence_url", main)
        self.assertIn("A verification method and HTTPS evidence source are required", main)
        self.assertIn("ON CONFLICT(user_id) DO UPDATE", main)
        self.assertIn("encrypted_payload BLOB NOT NULL", main)
        self.assertIn("cipher.encrypt(json.dumps(payload", main)
        self.assertIn("cipher.decrypt(bytes(row[\"encrypted_payload\"]))", main)
        self.assertIn("advocate_application_audit", main)
        self.assertIn("review_queue_viewed", main)
        self.assertIn('Cache-Control"] = "no-store, private', main)
        self.assertIn('Pragma"] = "no-cache', main)
        self.assertIn("full_name='',state_bar_council=''", main)
        self.assertIn('id="advocateApplicationForm"', page)
        self.assertIn("consent:f.get('consent')==='on'", page)
        self.assertIn("credentials:'same-origin'", page)
        self.assertIn("_current_user(request)", main)

    def test_public_network_page_remains_form_free(self):
        page = (ROOT / "static" / "advocate-network.html").read_text(encoding="utf-8")
        self.assertIn("Open private verification application", page)
        self.assertIn("No public profile is created", page)
        self.assertNotIn("<form", page.lower())


if __name__ == "__main__":
    unittest.main()
