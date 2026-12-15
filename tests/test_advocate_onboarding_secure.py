import os
import sqlite3
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path

from cryptography.fernet import Fernet
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.advocate_onboarding_secure import build_advocate_router


class EncryptedAdvocateOnboardingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp.name) / "accounts.sqlite3"
        self.old_key = os.environ.get("BHARATLEGAL_DOCUMENT_ENCRYPTION_KEY")
        self.old_reviewer_gate = os.environ.get("BHARATLEGAL_ADVOCATE_REVIEWER_WORKFLOW_ENABLED")
        os.environ["BHARATLEGAL_DOCUMENT_ENCRYPTION_KEY"] = Fernet.generate_key().decode()
        os.environ["BHARATLEGAL_ADVOCATE_REVIEWER_WORKFLOW_ENABLED"] = "true"

        @contextmanager
        def account_db():
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute("CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,email TEXT NOT NULL UNIQUE)")
            conn.executemany("INSERT OR IGNORE INTO users(id,email) VALUES(?,?)", [
                ("applicant-1", "advocate@example.in"),
                ("other-1", "other@example.in"),
                ("reviewer-1", "reviewer@example.in"),
            ])
            conn.commit()
            try:
                yield conn
                conn.commit()
            finally:
                conn.close()

        def current_user(request):
            token = request.cookies.get("test_session")
            users = {
                "applicant": {"id": "applicant-1", "email": "advocate@example.in"},
                "other": {"id": "other-1", "email": "other@example.in"},
                "reviewer": {"id": "reviewer-1", "email": "reviewer@example.in"},
            }
            if token not in users:
                raise HTTPException(401, "Please sign in.")
            return users[token]

        def require_staff(request):
            user = current_user(request)
            if user["id"] != "reviewer-1":
                raise HTTPException(403, "Staff access required.")
            return user

        app = FastAPI()
        app.include_router(build_advocate_router(account_db, current_user, require_staff))
        self.client = TestClient(app)
        self.db = account_db

    def tearDown(self):
        self.client.close()
        if self.old_key is None:
            os.environ.pop("BHARATLEGAL_DOCUMENT_ENCRYPTION_KEY", None)
        else:
            os.environ["BHARATLEGAL_DOCUMENT_ENCRYPTION_KEY"] = self.old_key
        if self.old_reviewer_gate is None:
            os.environ.pop("BHARATLEGAL_ADVOCATE_REVIEWER_WORKFLOW_ENABLED", None)
        else:
            os.environ["BHARATLEGAL_ADVOCATE_REVIEWER_WORKFLOW_ENABLED"] = self.old_reviewer_gate
        self.temp.cleanup()

    def payload(self):
        return {
            "full_name": "Asha Advocate",
            "bar_council": "Bar Council of Maharashtra and Goa",
            "enrollment_number": "MAH/1234/2018",
            "enrollment_year": 2018,
            "practice_state": "Maharashtra",
            "practice_city": "Pune",
            "practice_areas": ["Civil", "Commercial"],
            "evidence_reference": "Council record reference BC-123",
            "declaration": True,
        }

    def test_authenticated_submission_and_applicant_status(self):
        self.client.cookies.set("test_session", "applicant")
        response = self.client.post("/api/advocates/applications", json=self.payload())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "pending")
        mine = self.client.get("/api/advocates/applications/me").json()["application"]
        self.assertEqual(mine["practice_areas"], ["Civil", "Commercial"])
        self.assertEqual(mine["practice_city"], "Pune")
        self.assertEqual(self.client.post("/api/advocates/applications", json=self.payload()).status_code, 409)

    def test_sensitive_fields_are_encrypted_at_rest(self):
        self.client.cookies.set("test_session", "applicant")
        self.client.post("/api/advocates/applications", json=self.payload())
        with self.db() as conn:
            raw = conn.execute("SELECT encrypted_payload FROM advocate_applications_secure").fetchone()[0]
        self.assertNotIn(b"Asha Advocate", bytes(raw))
        self.assertNotIn(b"MAH/1234/2018", bytes(raw))

    def test_privacy_isolation_and_staff_only_queue(self):
        self.client.cookies.set("test_session", "applicant")
        self.client.post("/api/advocates/applications", json=self.payload())
        self.client.cookies.set("test_session", "other")
        self.assertIsNone(self.client.get("/api/advocates/applications/me").json()["application"])
        self.assertEqual(self.client.get("/api/advocates/staff/applications").status_code, 403)
        self.client.cookies.set("test_session", "reviewer")
        self.assertEqual(self.client.get("/api/advocates/staff/applications").json()["count"], 1)

    def test_staff_decision_and_audit(self):
        self.client.cookies.set("test_session", "applicant")
        app_id = self.client.post("/api/advocates/applications", json=self.payload()).json()["application_id"]
        self.client.cookies.set("test_session", "reviewer")
        result = self.client.post(f"/api/advocates/staff/applications/{app_id}/decision",
                                  json={"decision": "needs_information", "note": "Please provide a current official enrolment confirmation reference."})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["status"], "needs_information")
        audit = self.client.get(f"/api/advocates/staff/applications/{app_id}/audit").json()["events"]
        self.assertEqual([x["action"] for x in audit], ["submitted", "decision:needs_information"])

    def test_reviewer_actions_fail_closed_when_operator_gate_is_disabled(self):
        self.client.cookies.set("test_session", "reviewer")
        os.environ["BHARATLEGAL_ADVOCATE_REVIEWER_WORKFLOW_ENABLED"] = "false"
        response = self.client.get("/api/advocates/staff/applications")
        self.assertEqual(response.status_code, 503)

    def test_missing_encryption_key_fails_closed(self):
        self.client.cookies.set("test_session", "applicant")
        os.environ.pop("BHARATLEGAL_DOCUMENT_ENCRYPTION_KEY", None)
        response = self.client.post("/api/advocates/applications", json=self.payload())
        self.assertEqual(response.status_code, 503)


    def test_applicant_can_correct_and_resubmit_nonfinal_application(self):
        self.client.cookies.set("test_session", "applicant")
        self.client.post("/api/advocates/applications", json=self.payload())
        corrected = self.payload()
        corrected["practice_city"] = "Mumbai"
        response = self.client.put("/api/advocates/applications/me", json=corrected)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "pending")
        mine = self.client.get("/api/advocates/applications/me").json()["application"]
        self.assertEqual(mine["practice_city"], "Mumbai")
        self.assertEqual(mine["status"], "pending")

    def test_applicant_withdrawal_erases_payload_and_hides_from_review_queue(self):
        self.client.cookies.set("test_session", "applicant")
        self.client.post("/api/advocates/applications", json=self.payload())
        response = self.client.delete("/api/advocates/applications/me")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "withdrawn")
        mine = self.client.get("/api/advocates/applications/me").json()["application"]
        self.assertEqual(mine["status"], "withdrawn")
        self.assertNotIn("full_name", mine)
        with self.db() as conn:
            row = conn.execute("SELECT encrypted_payload,withdrawn_at FROM advocate_applications_secure").fetchone()
            self.assertIsNotNone(row["withdrawn_at"])
            self.assertNotIn(b"Asha Advocate", bytes(row["encrypted_payload"]))
        self.client.cookies.set("test_session", "reviewer")
        self.assertEqual(self.client.get("/api/advocates/staff/applications").json()["count"], 0)
        self.assertEqual(self.client.delete("/api/advocates/applications/me").status_code, 404)


if __name__ == "__main__":
    unittest.main()
