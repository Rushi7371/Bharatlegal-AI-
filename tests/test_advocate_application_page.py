import unittest
from pathlib import Path

from app.main import app


ROOT = Path(__file__).resolve().parents[1]


class AdvocateApplicationPageTests(unittest.TestCase):
    def test_application_page_route_is_registered(self):
        self.assertEqual(str(app.url_path_for("advocate_application_page")), "/advocate-application")
        self.assertEqual(str(app.url_path_for("account_page")), "/account")

    def test_application_page_is_signed_in_and_has_clear_consent(self):
        main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        page = (ROOT / "static" / "advocate-application.html").read_text(encoding="utf-8")
        self.assertIn("_current_user(request)", main)
        self.assertIn("BHARATLEGAL_ADVOCATE_DATA_ENCRYPTION_KEY", (ROOT / "app" / "advocate_intake.py").read_text(encoding="utf-8"))
        self.assertIn('name="consent"', page)
        self.assertIn('notice_version:"2026-12-v1"', page)
        self.assertIn("withdraw", page.lower())
        self.assertIn("encrypted storage", page.lower())
        self.assertNotIn("type=\"file\"", page.lower())
        self.assertIn("Aadhaar", page)
        self.assertIn("PAN", page)

    def test_account_page_supports_existing_users_without_public_registration(self):
        page = (ROOT / "static" / "account.html").read_text(encoding="utf-8")
        self.assertIn("/api/account/login", page)
        self.assertIn("New public registration is not available", page)
        self.assertIn("credentials:\"same-origin\"", page)

    def test_advocate_network_does_not_suggest_bar_council_contact_or_permission(self):
        page = (ROOT / "static" / "advocate-network.html").read_text(encoding="utf-8")
        self.assertNotIn("clarified with the relevant Bar Council", page)
        self.assertNotIn("where needed, clarified", page)
        self.assertIn('href="/advocate-application"', page)
        self.assertIn("independent legal technology platform", page)


if __name__ == "__main__":
    unittest.main()
