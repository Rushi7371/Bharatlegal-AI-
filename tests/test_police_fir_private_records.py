import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from starlette.requests import Request

from app.main import (
    PoliceFIRRecordCreate,
    police_fir_record_create,
    police_fir_record_search,
    police_fir_record_delete,
    _account_db,
)


def request():
    return Request({
        "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
        "method": "GET", "scheme": "https", "path": "/",
        "raw_path": b"/", "query_string": b"", "headers": [],
        "client": ("test", 1), "server": ("test", 443),
    })


class PrivateFirRecordIsolationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "accounts.sqlite3"
        self.owner = {"id": "user-one", "email": "one@example.test"}
        self.other = {"id": "user-two", "email": "two@example.test"}
        self.db_patch = patch("app.main._ACCOUNT_DB", self.db)
        self.db_patch.start()
        with _account_db() as conn:
            for user in (self.owner, self.other):
                conn.execute(
                    "INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                    (user["id"], user["email"], "hash", "salt", "2026-12-03"),
                )

    def tearDown(self):
        self.db_patch.stop()
        self.tmp.cleanup()

    def body(self):
        return PoliceFIRRecordCreate(
            jurisdiction="Maharashtra",
            district="Pune",
            police_station="Shivajinagar",
            fir_number="45/2026",
            year=2026,
            acts_sections="BNS section reference",
            allegation_summary="Limited test fixture; not a real FIR",
            source_name="User supplied test fixture",
            source_reference="https://example.test/record/45",
            access_basis="Authorised test fixture for account isolation",
        )

    def call_as(self, user, fn, *args):
        with patch("app.main._require_privacy_consent", return_value=user):
            return fn(*args, request())

    def test_fir_records_are_isolated_between_accounts(self):
        created = self.call_as(self.owner, police_fir_record_create, self.body())
        self.assertTrue(created["ok"])

        owner_results = self.call_as(self.owner, police_fir_record_search)
        other_results = self.call_as(self.other, police_fir_record_search)

        self.assertEqual(owner_results["count"], 1)
        self.assertEqual(other_results["count"], 0)
        self.assertEqual(owner_results["records"][0]["fir_number"], "45/2026")

    def test_another_account_cannot_delete_record(self):
        created = self.call_as(self.owner, police_fir_record_create, self.body())
        with patch("app.main._require_privacy_consent", return_value=self.other):
            with self.assertRaises(HTTPException) as caught:
                police_fir_record_delete(created["record_id"], request())
        self.assertEqual(caught.exception.status_code, 404)
        self.assertEqual(self.call_as(self.owner, police_fir_record_search)["count"], 1)

    def test_storage_consent_is_required_before_database_write(self):
        with patch("app.main._require_privacy_consent", side_effect=HTTPException(403, "consent required")):
            with self.assertRaises(HTTPException) as caught:
                police_fir_record_create(self.body(), request())
        self.assertEqual(caught.exception.status_code, 403)
        with _account_db() as conn:
            tables = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='police_fir_records'"
            ).fetchone()
        self.assertIsNone(tables)


if __name__ == "__main__":
    unittest.main()
