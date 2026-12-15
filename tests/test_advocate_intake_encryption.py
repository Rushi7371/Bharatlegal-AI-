import os
import sqlite3
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from cryptography.fernet import Fernet
from fastapi import HTTPException
from starlette.requests import Request
from starlette.responses import Response

from app.advocate_intake import AdvocateApplicationInput, build_advocate_router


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
        self.router = build_advocate_router(self.account_db, self.applicant, self.staff)
        self.endpoints = {route.path: route.endpoint for route in self.router.routes}

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def request():
        return Request({
            "type": "http", "http_version": "1.1", "method": "POST", "scheme": "https",
            "path": "/", "raw_path": b"/", "query_string": b"", "headers": [],
            "server": ("testserver", 443), "client": ("testclient", 50000),
        })

    @staticmethod
    def applicant(_request):
        return {"id": "applicant-1", "email": "applicant@example.test"}

    @staticmethod
    def staff(_request):
        return {"id": "staff-1", "role": "admin"}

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
            response = Response()
            submitted = self.endpoints["/api/advocate/applications"](
                AdvocateApplicationInput(**self.payload()), self.request(), response
            )
            app_id = submitted["application_id"]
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

            own = self.endpoints["/api/advocate/applications/me"](self.request(), Response())
            self.assertEqual(own["application"]["status"], "pending")
            queue = self.endpoints["/api/advocate/staff/applications"](
                self.request(), Response(), "pending", 50
            )
            self.assertEqual(queue["applications"][0]["application"]["full_name"], "Test Advocate")

    def test_missing_key_fails_closed_without_storing_plaintext(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(HTTPException) as caught:
                self.endpoints["/api/advocate/applications"](
                    AdvocateApplicationInput(**self.payload()), self.request(), Response()
                )
            self.assertEqual(caught.exception.status_code, 503)
            with self.account_db() as conn:
                tables = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='advocate_applications'"
                ).fetchall()
            self.assertEqual(tables, [])

    def test_staff_queue_uses_injected_mfa_gate(self):
        def deny_staff(_request):
            raise HTTPException(403, "STAFF_MFA_STEP_UP_REQUIRED")
        router = build_advocate_router(self.account_db, self.applicant, deny_staff)
        endpoint = next(r.endpoint for r in router.routes if r.path == "/api/advocate/staff/applications")
        with patch.dict(os.environ, {"BHARATLEGAL_ADVOCATE_DATA_ENCRYPTION_KEY": self.key}):
            with self.assertRaises(HTTPException) as caught:
                endpoint(self.request(), Response(), "pending", 50)
        self.assertEqual(caught.exception.status_code, 403)
        self.assertEqual(caught.exception.detail, "STAFF_MFA_STEP_UP_REQUIRED")

    def test_withdrawal_removes_encrypted_application_payload(self):
        with patch.dict(os.environ, {"BHARATLEGAL_ADVOCATE_DATA_ENCRYPTION_KEY": self.key}):
            submitted = self.endpoints["/api/advocate/applications"](
                AdvocateApplicationInput(**self.payload()), self.request(), Response()
            )
            withdrawn = self.endpoints["/api/advocate/applications/me/withdraw"](
                self.request(), Response()
            )
            self.assertEqual(withdrawn["status"], "withdrawn")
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
            self.endpoints["/api/advocate/applications"](
                AdvocateApplicationInput(**self.payload()), self.request(), Response()
            )
            with self.account_db() as conn:
                app_id = conn.execute("SELECT id FROM advocate_applications").fetchone()[0]
                with self.assertRaises(sqlite3.IntegrityError):
                    conn.execute(
                        "UPDATE advocate_application_audit SET action='tampered' WHERE application_id=?",
                        (app_id,),
                    )


if __name__ == "__main__":
    unittest.main()
