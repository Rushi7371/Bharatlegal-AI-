import os
import sqlite3
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from cryptography.fernet import Fernet
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from app.advocate_intake import build_advocate_router


class AdvocateIntakeSecurityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp.name) / "accounts.sqlite3"
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute("""CREATE TABLE users (
                id TEXT PRIMARY KEY, email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL, password_salt TEXT NOT NULL,
                created_at TEXT NOT NULL
            )""")
            conn.execute(
                "INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                ("applicant-1", "applicant@example.test", "x", "x", "2026-12-15T00:00:00+00:00"),
            )
        self.key = Fernet.generate_key().decode("ascii")

        @contextmanager
        def account_db():
            conn = sqlite3.connect(self.db_path, timeout=5)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys=ON")
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()

        self.account_db = account_db

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def applicant(_request):
        return {"id": "applicant-1", "email": "applicant@example.test"}

    @staticmethod
    def staff(_request):
        return {"id": "staff-1", "role": "admin"}

    def build_client(self, require_staff=None):
        app = FastAPI()
        app.include_router(build_advocate_router(
            self.account_db, self.applicant, require_staff or self.staff
        ))
        return TestClient(app)

    def payload(self):
        return {
            "full_name": "Test Advocate",
            "state_bar_council": "Bar Council of Maharashtra & Goa",
            "enrolment_number": "MAH/1234/2019",
            "enrolment_year": 2019,
            "practice_state": "Maharashtra",
            "practice_city": "Pune",
            "practice_areas": ["Civil", "Commercial"],
            "languages": ["Marathi", "English"],
            "consent": True,
            "notice_version": "2026-12-v1",
        }

    def test_application_is_encrypted_and_staff_review_requires_gate(self):
        with patch.dict(os.environ, {"BHARATLEGAL_ADVOCATE_DATA_ENCRYPTION_KEY": self.key}):
            client = self.build_client()
            submitted = client.post("/api/advocate/applications", json=self.payload())
            self.assertEqual(submitted.status_code, 200, submitted.text)
            app_id = submitted.json()["application_id"]

            with self.account_db() as conn:
                row = conn.execute(
                    "SELECT encrypted_payload,status FROM advocate_applications WHERE id=?",
                    (app_id,),
                ).fetchone()
                audit_count = conn.execute(
                    "SELECT COUNT(*) FROM advocate_application_audit WHERE application_id=?",
                    (app_id,),
                ).fetchone()[0]
            self.assertEqual(row["status"], "pending")
            self.assertNotIn(b"Test Advocate", bytes(row["encrypted_payload"]))
            self.assertGreaterEqual(audit_count, 1)

            own = client.get("/api/advocate/applications/me")
            self.assertEqual(own.status_code, 200)
            self.assertEqual(own.json()["application"]["status"], "pending")

            queue = client.get("/api/advocate/staff/applications")
            self.assertEqual(queue.status_code, 200, queue.text)
            self.assertEqual(queue.json()["applications"][0]["application"]["full_name"], "Test Advocate")

    def test_missing_key_fails_closed_without_storing_plaintext(self):
        with patch.dict(os.environ, {}, clear=True):
            client = self.build_client()
            response = client.post("/api/advocate/applications", json=self.payload())
            self.assertEqual(response.status_code, 503)
            with self.account_db() as conn:
                tables = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='advocate_applications'"
                ).fetchall()
            self.assertEqual(tables, [])

    def test_staff_queue_uses_injected_mfa_gate(self):
        def deny_staff(_request):
            raise HTTPException(403, "STAFF_MFA_STEP_UP_REQUIRED")
        with patch.dict(os.environ, {"BHARATLEGAL_ADVOCATE_DATA_ENCRYPTION_KEY": self.key}):
            client = self.build_client(require_staff=deny_staff)
            response = client.get("/api/advocate/staff/applications")
            self.assertEqual(response.status_code, 403)
            self.assertEqual(response.json()["detail"], "STAFF_MFA_STEP_UP_REQUIRED")

    def test_withdrawal_removes_encrypted_application_payload(self):
        with patch.dict(os.environ, {"BHARATLEGAL_ADVOCATE_DATA_ENCRYPTION_KEY": self.key}):
            client = self.build_client()
            submitted = client.post("/api/advocate/applications", json=self.payload())
            self.assertEqual(submitted.status_code, 200, submitted.text)
            withdrawn = client.post("/api/advocate/applications/me/withdraw", json={})
            self.assertEqual(withdrawn.status_code, 200, withdrawn.text)
            with self.account_db() as conn:
                row = conn.execute(
                    "SELECT encrypted_payload,status FROM advocate_applications WHERE user_id='applicant-1'"
                ).fetchone()
                actions = [r[0] for r in conn.execute(
                    "SELECT action FROM advocate_application_audit ORDER BY id"
                ).fetchall()]
            self.assertIsNone(row["encrypted_payload"])
            self.assertEqual(row["status"], "withdrawn")
            self.assertIn("application_withdrawn", actions)

    def test_audit_log_rejects_mutation(self):
        with patch.dict(os.environ, {"BHARATLEGAL_ADVOCATE_DATA_ENCRYPTION_KEY": self.key}):
            client = self.build_client()
            submitted = client.post("/api/advocate/applications", json=self.payload())
            self.assertEqual(submitted.status_code, 200, submitted.text)
            with self.account_db() as conn:
                app_id = conn.execute("SELECT id FROM advocate_applications").fetchone()[0]
                with self.assertRaises(sqlite3.IntegrityError):
                    conn.execute(
                        "UPDATE advocate_application_audit SET action='tampered' WHERE application_id=?",
                        (app_id,),
                    )


if __name__ == "__main__":
    unittest.main()
