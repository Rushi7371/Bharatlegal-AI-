import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from starlette.requests import Request
from fastapi import HTTPException

from app.main import (
    _ACCOUNT_DB, PrivacyConsentUpdate, PrivacyRequestCreate,
    privacy_notice, privacy_dashboard, privacy_update_consent,
    privacy_create_request, _require_privacy_consent,
)


def fake_request():
    return Request({"type": "http", "method": "GET", "path": "/", "headers": [], "query_string": b"", "server": ("test", 80), "client": ("127.0.0.1", 1234), "scheme": "http"})


class PrivacyFoundationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "test.sqlite3"
        self.user = {"id": "privacy-test-user", "email": "test@example.com"}
        with patch("app.main._ACCOUNT_DB", self.db):
            from app.main import _account_db
            with _account_db() as conn:
                conn.execute(
                    "INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                    (self.user["id"], self.user["email"], "hash", "salt", "2026-11-30T00:00:00+00:00"),
                )

    def tearDown(self):
        self.temp.cleanup()

    def test_public_notice_describes_purposes_and_limits(self):
        notice = privacy_notice()
        self.assertEqual(notice["version"], "2026-11-30-v1")
        self.assertIn("ai_processing", [p["code"] for p in notice["purposes"]])
        self.assertTrue(any("does not immediately delete" in item for item in notice["important_limits"]))

    def test_dashboard_is_account_scoped_and_initially_has_no_optional_grants(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            result = privacy_dashboard(fake_request())
        self.assertEqual(result["user"]["email"], "test@example.com")
        self.assertEqual(result["stored_matter_count"], 0)
        optional = [p for p in result["purposes"] if not p["required"]]
        self.assertTrue(all(p["preference"] is None for p in optional))

    def test_user_can_record_and_withdraw_optional_purpose_preference(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            granted = privacy_update_consent(PrivacyConsentUpdate(purpose="ai_processing", granted=True), fake_request())
            withdrawn = privacy_update_consent(PrivacyConsentUpdate(purpose="ai_processing", granted=False), fake_request())
            result = privacy_dashboard(fake_request())
        self.assertTrue(granted["granted"])
        self.assertFalse(withdrawn["granted"])
        saved = next(p for p in result["purposes"] if p["code"] == "ai_processing")
        self.assertFalse(saved["preference"]["granted"])

    def test_unknown_purpose_and_disabling_required_account_security_are_rejected(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            with self.assertRaises(HTTPException) as unknown:
                privacy_update_consent(PrivacyConsentUpdate(purpose="unknown", granted=True), fake_request())
            with self.assertRaises(HTTPException) as required:
                privacy_update_consent(PrivacyConsentUpdate(purpose="account_service", granted=False), fake_request())
        self.assertEqual(unknown.exception.status_code, 422)
        self.assertEqual(required.exception.status_code, 422)

    def test_access_correction_erasure_and_grievance_requests_are_recorded(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            created = privacy_create_request(PrivacyRequestCreate(request_type="erasure", message="Please review my request."), fake_request())
            result = privacy_dashboard(fake_request())
        self.assertEqual(created["status"], "received")
        self.assertIn("does not itself complete", created["message"])
        self.assertEqual(result["requests"][0]["request_type"], "erasure")
        self.assertEqual(result["requests"][0]["status"], "received")

    def test_ai_processing_fails_closed_without_recorded_consent(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            with self.assertRaises(HTTPException) as caught:
                _require_privacy_consent(fake_request(), "ai_processing")
        self.assertEqual(caught.exception.status_code, 403)
        self.assertEqual(caught.exception.detail["code"], "PRIVACY_CONSENT_REQUIRED")

    def test_ai_processing_is_allowed_after_current_notice_consent(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            privacy_update_consent(PrivacyConsentUpdate(purpose="ai_processing", granted=True), fake_request())
            user = _require_privacy_consent(fake_request(), "ai_processing")
        self.assertEqual(user["id"], self.user["id"])

    def test_ai_processing_requires_reconsent_after_notice_version_changes(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            privacy_update_consent(PrivacyConsentUpdate(purpose="ai_processing", granted=True), fake_request())
            from app.main import _account_db
            with _account_db() as conn:
                conn.execute("UPDATE privacy_consents SET notice_version='old-version' WHERE user_id=? AND purpose='ai_processing'", (self.user["id"],))
            with self.assertRaises(HTTPException) as caught:
                _require_privacy_consent(fake_request(), "ai_processing")
        self.assertEqual(caught.exception.status_code, 403)
        self.assertEqual(caught.exception.detail["code"], "PRIVACY_NOTICE_REVIEW_REQUIRED")

    def test_invalid_request_type_is_rejected(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._current_user", return_value=self.user):
            with self.assertRaises(HTTPException) as caught:
                privacy_create_request(PrivacyRequestCreate(request_type="delete_everything"), fake_request())
        self.assertEqual(caught.exception.status_code, 422)


if __name__ == "__main__":
    unittest.main()
