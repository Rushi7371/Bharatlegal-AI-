import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cryptography.fernet import Fernet, InvalidToken
from fastapi import HTTPException, Response

from app import main


class AdvocateIntakeBehaviorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "accounts.sqlite3"
        self.db_patch = patch.object(main, "_ACCOUNT_DB", self.db_path)
        self.db_patch.start()
        self.user = {"id": "applicant-1", "email": "applicant@example.test"}
        self.key = Fernet.generate_key()
        self.cipher = Fernet(self.key)
        self.cipher_patch = patch.object(main, "_document_cipher", return_value=(self.cipher, InvalidToken))
        self.cipher_patch.start()
        with main._account_db() as conn:
            conn.execute(
                "INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                (self.user["id"], self.user["email"], "x", "00", "2026-01-01T00:00:00+00:00"),
            )

    def tearDown(self):
        self.cipher_patch.stop()
        self.db_patch.stop()
        self.tmp.cleanup()

    def payload(self):
        return {
            "full_name": "Test Advocate",
            "state_bar_council": "Bar Council of Maharashtra & Goa",
            "enrolment_number": "MAH/1234/2020",
            "enrolment_year": 2020,
            "practice_areas": ["Civil", "Criminal"],
            "languages": ["Marathi", "English"],
            "court_locations": "Pune District Court",
            "contact_email": "advocate@example.test",
            "consent": True,
        }

    def test_submit_encrypts_sensitive_fields_and_audits_submission(self):
        with patch.object(main, "_current_user", return_value=self.user):
            response = Response()
            result = main.submit_advocate_application(self.payload(), object(), response)
        self.assertEqual(result["application"]["full_name"], "Test Advocate")
        self.assertEqual(response.headers["Cache-Control"], "no-store, private")
        with main._account_db() as conn:
            row = conn.execute("SELECT * FROM advocate_applications WHERE user_id=?", (self.user["id"],)).fetchone()
            audit = conn.execute("SELECT action FROM advocate_application_audit WHERE application_id=?", (row["id"],)).fetchall()
        self.assertEqual(row["full_name"], "")
        self.assertEqual(row["enrolment_number"], "")
        self.assertTrue(bytes(row["encrypted_payload"]))
        self.assertEqual(self.cipher.decrypt(bytes(row["encrypted_payload"])).decode(), json.dumps(
            {**{k: v for k, v in self.payload().items() if k != "consent"},
             "enrolment_year": 2020, "reviewer_note": "", "verification_method": "", "evidence_url": ""},
            separators=(",", ":"),
        ))
        self.assertEqual([item["action"] for item in audit], ["submitted_or_updated"])

    def test_consent_is_required_before_any_record_is_written(self):
        body = self.payload()
        body["consent"] = False
        with patch.object(main, "_current_user", return_value=self.user):
            with self.assertRaises(HTTPException) as raised:
                main.submit_advocate_application(body, object(), Response())
        self.assertEqual(raised.exception.status_code, 422)
        with main._account_db() as conn:
            count = conn.execute("SELECT COUNT(*) FROM advocate_applications").fetchone()[0]
        self.assertEqual(count, 0)

    def test_reviewer_access_requires_configured_immutable_user_id(self):
        with patch.object(main, "_current_user", return_value={"id": "attacker", "email": "reviewer@example.test"}), patch.dict(
            "os.environ", {"BHARATLEGAL_VERIFICATION_ADMIN_USER_IDS": "", "BHARATLEGAL_VERIFICATION_ADMIN_EMAILS": "reviewer@example.test"}
        ):
            with self.assertRaises(HTTPException) as raised:
                main.list_advocate_applications_for_review(object(), Response())
        self.assertEqual(raised.exception.status_code, 403)

    def test_legacy_plaintext_rows_are_encrypted_and_cleared(self):
        with main._account_db() as conn:
            conn.execute(
                """INSERT INTO advocate_applications
                (id,user_id,full_name,state_bar_council,enrolment_number,enrolment_year,
                 practice_areas,languages,court_locations,contact_email,consent_at,status,
                 reviewer_note,verification_method,evidence_url,created_at,updated_at)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                ("legacy-1", self.user["id"], "Legacy Advocate", "BCMG", "OLD/1", 2018,
                 '["Civil"]', '["Marathi"]', "Pune", "legacy@example.test",
                 "2026-01-01T00:00:00+00:00", "pending", "", "", "",
                 "2026-01-01T00:00:00+00:00", "2026-01-01T00:00:00+00:00"),
            )
            main._advocate_application_schema(conn)
            row = conn.execute("SELECT * FROM advocate_applications WHERE id='legacy-1'").fetchone()
        self.assertEqual(row["full_name"], "")
        self.assertEqual(row["enrolment_number"], "")
        restored = json.loads(self.cipher.decrypt(bytes(row["encrypted_payload"])).decode())
        self.assertEqual(restored["full_name"], "Legacy Advocate")
        self.assertEqual(restored["practice_areas"], ["Civil"])

    def test_invalid_ciphertext_fails_closed(self):
        with main._account_db() as conn:
            conn.execute(
                """INSERT INTO advocate_applications
                (id,user_id,consent_at,status,encrypted_payload,created_at,updated_at)
                VALUES(?,?,?,?,?,?,?)""",
                ("bad-1", self.user["id"], "2026-01-01T00:00:00+00:00", "pending",
                 b"not-a-fernet-token", "2026-01-01T00:00:00+00:00", "2026-01-01T00:00:00+00:00"),
            )
            row = conn.execute("SELECT * FROM advocate_applications WHERE id='bad-1'").fetchone()
        with self.assertRaises(HTTPException) as raised:
            main._advocate_application_payload(row)
        self.assertEqual(raised.exception.status_code, 503)


    def test_applicant_can_only_read_their_own_application(self):
        other = {"id": "applicant-2", "email": "other@example.test"}
        with main._account_db() as conn:
            conn.execute(
                "INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                (other["id"], other["email"], "x", "00", "2026-01-01T00:00:00+00:00"),
            )
        with patch.object(main, "_current_user", return_value=other):
            main.submit_advocate_application(self.payload(), object(), Response())
        with patch.object(main, "_current_user", return_value=self.user):
            response = Response()
            result = main.get_my_advocate_application(object(), response)
        self.assertIsNone(result["application"])
        self.assertEqual(response.headers["Cache-Control"], "no-store, private")

    def test_reviewer_can_mark_verified_only_with_method_and_https_evidence(self):
        with patch.object(main, "_current_user", return_value=self.user):
            submitted = main.submit_advocate_application(self.payload(), object(), Response())
        application_id = submitted["application"]["id"]
        reviewer = {"id": "reviewer-account-1", "email": "reviewer@example.test"}
        with patch.dict("os.environ", {"BHARATLEGAL_VERIFICATION_ADMIN_USER_IDS": reviewer["id"]}), patch.object(
            main, "_current_user", return_value=reviewer
        ):
            with self.assertRaises(HTTPException) as raised:
                main.review_advocate_application(application_id, {
                    "status": "verified", "verification_method": "Checked records",
                    "evidence_url": "http://example.test/evidence",
                }, object(), Response())
            self.assertEqual(raised.exception.status_code, 422)
            response = Response()
            result = main.review_advocate_application(application_id, {
                "status": "verified", "verification_method": "Checked original enrolment register",
                "evidence_url": "https://barcouncil.example.test/record/123",
                "reviewer_note": "Evidence reviewed",
            }, object(), response)
        self.assertEqual(result["application"]["status"], "verified")
        self.assertEqual(result["application"]["verification_method"], "Checked original enrolment register")
        self.assertEqual(response.headers["Cache-Control"], "no-store, private")
        with main._account_db() as conn:
            events = conn.execute(
                "SELECT action FROM advocate_application_audit WHERE application_id=? ORDER BY id",
                (application_id,),
            ).fetchall()
        self.assertEqual([row["action"] for row in events], ["submitted_or_updated", "review_status_verified"])


if __name__ == "__main__":
    unittest.main()
