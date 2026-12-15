import sqlite3
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.advocate_onboarding import build_advocate_router


class AdvocateOnboardingApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp.name) / "accounts.sqlite3"

        @contextmanager
        def account_db():
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY, email TEXT NOT NULL UNIQUE
                )
            """)
            conn.commit()
            try:
                yield conn
                conn.commit()
            finally:
                conn.close()

        self.account_db = account_db
        with self.account_db() as conn:
            conn.executemany(
                "INSERT OR IGNORE INTO users(id,email) VALUES(?,?)",
                [
                    ("applicant-1", "advocate@example.in"),
                    ("applicant-2", "other@example.in"),
                    ("reviewer-1", "reviewer@example.in"),
                ],
            )

        def current_user(request):
            token = request.cookies.get("test_session")
            users = {
                "applicant": {"id": "applicant-1", "email": "advocate@example.in"},
                "other": {"id": "applicant-2", "email": "other@example.in"},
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

    def tearDown(self):
        self.client.close()
        self.temp.cleanup()

    def _payload(self):
        return {
            "full_name": "Asha Advocate",
            "bar_council": "Bar Council of Maharashtra and Goa",
            "enrollment_number": "MAH/1234/2018",
            "enrollment_year": 2018,
            "practice_state": "Maharashtra",
            "practice_city": "Pune",
            "practice_areas": ["Civil", "Commercial"],
            "evidence_reference": "Bar Council verification reference BC-123",
            "declaration": True,
        }

    def test_applicant_submission_status_and_duplicate_protection(self):
        self.client.cookies.set("test_session", "applicant")
        submitted = self.client.post("/api/advocates/applications", json=self._payload())
        self.assertEqual(submitted.status_code, 200)
        self.assertEqual(submitted.json()["status"], "pending")
        status = self.client.get("/api/advocates/applications/me")
        self.assertEqual(status.status_code, 200)
        self.assertEqual(status.json()["application"]["practice_areas"], ["Civil", "Commercial"])
        duplicate = self.client.post("/api/advocates/applications", json=self._payload())
        self.assertEqual(duplicate.status_code, 409)

    def test_application_is_private_and_staff_queue_is_role_gated(self):
        self.client.cookies.set("test_session", "applicant")
        self.client.post("/api/advocates/applications", json=self._payload())
        self.client.cookies.set("test_session", "other")
        self.assertIsNone(self.client.get("/api/advocates/applications/me").json()["application"])
        self.assertEqual(self.client.get("/api/advocates/staff/applications").status_code, 403)
        self.client.cookies.set("test_session", "reviewer")
        queue = self.client.get("/api/advocates/staff/applications")
        self.assertEqual(queue.status_code, 200)
        self.assertEqual(queue.json()["count"], 1)
        self.assertEqual(queue.json()["applications"][0]["status"], "pending")

    def test_reviewer_decision_is_audited_and_terminal_decisions_cannot_be_overwritten(self):
        self.client.cookies.set("test_session", "applicant")
        application_id = self.client.post(
            "/api/advocates/applications", json=self._payload()
        ).json()["application_id"]
        self.client.cookies.set("test_session", "reviewer")
        decision = {"decision": "approved", "note": "Enrollment independently confirmed with issuing council."}
        response = self.client.post(
            f"/api/advocates/staff/applications/{application_id}/decision", json=decision
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "approved")
        audit = self.client.get(f"/api/advocates/staff/applications/{application_id}/audit")
        self.assertEqual(audit.status_code, 200)
        self.assertEqual([event["action"] for event in audit.json()["events"]], ["submitted", "decision:approved"])
        self.assertEqual(
            self.client.post(
                f"/api/advocates/staff/applications/{application_id}/decision",
                json={"decision": "rejected", "note": "Second decision should be blocked."},
            ).status_code,
            409,
        )

    def test_missing_session_and_false_declaration_are_rejected(self):
        self.assertEqual(
            self.client.post("/api/advocates/applications", json=self._payload()).status_code,
            401,
        )
        self.client.cookies.set("test_session", "applicant")
        payload = self._payload()
        payload["declaration"] = False
        self.assertEqual(
            self.client.post("/api/advocates/applications", json=payload).status_code,
            422,
        )


if __name__ == "__main__":
    unittest.main()
