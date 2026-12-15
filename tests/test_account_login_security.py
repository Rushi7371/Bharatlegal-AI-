import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from starlette.requests import Request
from starlette.responses import Response

from app.main import (
    AccountCredentials,
    _account_db,
    _password_digest,
    _verify_password,
    account_login,
)


def login_request():
    return Request({
        "type": "http", "method": "POST", "path": "/api/account/login",
        "headers": [], "query_string": b"", "server": ("test", 443),
        "client": ("127.0.0.1", 1234), "scheme": "https",
    })


class AccountLoginSecurityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "accounts.sqlite3"
        self.email = "known@example.com"
        self.password = "CorrectHorseBatteryStaple123"
        self.salt = b"0123456789abcdef"
        with patch("app.main._ACCOUNT_DB", self.db):
            with _account_db() as conn:
                conn.execute(
                    "INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                    ("known-user", self.email,
                     _password_digest(self.password, self.salt), self.salt.hex(), "2026-12-15"),
                )

    def tearDown(self):
        self.temp.cleanup()

    def test_valid_login_creates_a_session_for_the_matching_account(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._account_rate_limit"), patch(
            "app.main._session_secret"
        ), patch("app.main._new_session") as new_session:
            result = account_login(
                AccountCredentials(email=self.email, password=self.password),
                login_request(), Response(),
            )
        self.assertEqual(result["user"], {"id": "known-user", "email": self.email})
        new_session.assert_called_once()

    def test_valid_password_verifies(self):
        self.assertTrue(_verify_password(
            self.password, _password_digest(self.password, self.salt), self.salt.hex()
        ))

    def test_invalid_password_verifies_false(self):
        self.assertFalse(_verify_password(
            "incorrect-password", _password_digest(self.password, self.salt), self.salt.hex()
        ))

    def test_malformed_or_short_salt_fails_closed(self):
        self.assertFalse(_verify_password("any-password", "not-a-hash", "not-hex"))
        self.assertFalse(_verify_password("any-password", "not-a-hash", "00"))

    def test_login_uses_generic_error_for_unknown_email(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._account_rate_limit"), patch(
            "app.main._password_digest", wraps=_password_digest
        ) as digest, patch("app.main._session_secret") as session_secret:
            with self.assertRaises(HTTPException) as caught:
                account_login(
                    AccountCredentials(email="unknown@example.com", password=self.password),
                    login_request(), Response(),
                )
        self.assertEqual(caught.exception.status_code, 401)
        self.assertEqual(caught.exception.detail, "Email or password is incorrect.")
        self.assertEqual(digest.call_count, 1)
        session_secret.assert_not_called()

    def test_login_uses_same_generic_error_and_hash_work_for_wrong_password(self):
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._account_rate_limit"), patch(
            "app.main._password_digest", wraps=_password_digest
        ) as digest, patch("app.main._session_secret") as session_secret:
            with self.assertRaises(HTTPException) as caught:
                account_login(
                    AccountCredentials(email=self.email, password="incorrect-password"),
                    login_request(), Response(),
                )
        self.assertEqual(caught.exception.status_code, 401)
        self.assertEqual(caught.exception.detail, "Email or password is incorrect.")
        self.assertEqual(digest.call_count, 1)
        session_secret.assert_not_called()

    def test_corrupt_legacy_password_salt_fails_closed_without_server_error(self):
        with patch("app.main._ACCOUNT_DB", self.db):
            with _account_db() as conn:
                conn.execute("UPDATE users SET password_salt='broken' WHERE email=?", (self.email,))
        with patch("app.main._ACCOUNT_DB", self.db), patch("app.main._account_rate_limit"), patch(
            "app.main._password_digest", wraps=_password_digest
        ) as digest:
            with self.assertRaises(HTTPException) as caught:
                account_login(
                    AccountCredentials(email=self.email, password=self.password),
                    login_request(), Response(),
                )
        self.assertEqual(caught.exception.status_code, 401)
        self.assertEqual(caught.exception.detail, "Email or password is incorrect.")
        self.assertEqual(digest.call_count, 1)


if __name__ == "__main__":
    unittest.main()
