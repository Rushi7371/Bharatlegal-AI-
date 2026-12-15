import hashlib
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from starlette.requests import Request
from starlette.responses import Response

from app.staff_mfa_store import ensure_staff_mfa_schema

from app.main import (
    _account_db,
    _current_user,
    _require_staff,
    account_logout,
    account_revoke_all_sessions,
)


def request_with_cookie(token):
    return Request({
        "type": "http", "method": "POST", "path": "/api/account/logout",
        "headers": [(b"cookie", f"bharatlegal_session={token}".encode())],
        "query_string": b"", "server": ("test", 80),
        "client": ("127.0.0.1", 1234), "scheme": "https",
    })


class AccountSecurityRegressionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "accounts.sqlite3"
        self.user = {"id": "security-user", "email": "user@example.com"}
        with patch("app.main._ACCOUNT_DB", self.db):
            with _account_db() as conn:
                conn.execute(
                    "INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                    (self.user["id"], self.user["email"], "hash", "salt", "2026-12-01"),
                )

    def tearDown(self):
        self.temp.cleanup()

    def _insert_session(self, token, expires_at):
        with patch("app.main._ACCOUNT_DB", self.db):
            with _account_db() as conn:
                conn.execute(
                    "INSERT INTO sessions(token_hash,user_id,expires_at,created_at) VALUES(?,?,?,?)",
                    (hashlib.sha256(token.encode()).hexdigest(), self.user["id"],
                     expires_at, "2026-12-01T00:00:00+00:00"),
                )

    def test_current_user_accepts_only_a_valid_unexpired_database_session(self):
        token = "valid-session-token"
        self._insert_session(token, int(time.time()) + 300)
        with patch("app.main._ACCOUNT_DB", self.db):
            self.assertEqual(_current_user(request_with_cookie(token)), self.user)

    def test_expired_session_is_rejected(self):
        token = "expired-session-token"
        self._insert_session(token, int(time.time()) - 1)
        with patch("app.main._ACCOUNT_DB", self.db):
            with self.assertRaises(HTTPException) as caught:
                _current_user(request_with_cookie(token))
        self.assertEqual(caught.exception.status_code, 401)

    def test_logout_revokes_server_side_session_not_only_cookie(self):
        token = "logout-session-token"
        self._insert_session(token, int(time.time()) + 300)
        request = request_with_cookie(token)
        response = Response()
        with patch("app.main._ACCOUNT_DB", self.db):
            result = account_logout(request, response)
            self.assertTrue(result["ok"])
            with self.assertRaises(HTTPException) as caught:
                _current_user(request)
        self.assertEqual(caught.exception.status_code, 401)
        self.assertIn("bharatlegal_session", response.headers.get("set-cookie", ""))

    def test_revoke_all_sessions_invalidates_every_device_and_clears_cookie(self):
        current = "current-device-session"
        other = "other-device-session"
        self._insert_session(current, int(time.time()) + 300)
        self._insert_session(other, int(time.time()) + 600)
        request = request_with_cookie(current)
        response = Response()
        with patch("app.main._ACCOUNT_DB", self.db):
            result = account_revoke_all_sessions(request, response)
            self.assertEqual(result, {"ok": True, "revoked_sessions": 2})
            with self.assertRaises(HTTPException) as caught:
                _current_user(request)
            with _account_db() as conn:
                remaining = conn.execute(
                    "SELECT COUNT(*) FROM sessions WHERE user_id=?", (self.user["id"],)
                ).fetchone()[0]
        self.assertEqual(caught.exception.status_code, 401)
        self.assertEqual(remaining, 0)
        self.assertIn("bharatlegal_session", response.headers.get("set-cookie", ""))

    def test_revoke_all_sessions_requires_a_valid_authenticated_session(self):
        response = Response()
        with patch("app.main._ACCOUNT_DB", self.db):
            with self.assertRaises(HTTPException) as caught:
                account_revoke_all_sessions(request_with_cookie("unknown-token"), response)
        self.assertEqual(caught.exception.status_code, 401)

    def test_staff_role_is_resolved_from_server_allowlist_not_client_input(self):
        request = request_with_cookie("not-used")
        with patch("app.main._current_user", return_value=self.user), patch.dict(
            "os.environ", {"BHARATLEGAL_ADMIN_EMAILS": "admin@example.com",
                           "BHARATLEGAL_ADVOCATE_REVIEWER_EMAILS": ""}
        ):
            with self.assertRaises(HTTPException) as caught:
                _require_staff(request)
        self.assertEqual(caught.exception.status_code, 403)

    def test_allowlisted_staff_role_is_returned_from_server_configuration(self):
        staff = self.user
        with patch("app.main._ACCOUNT_DB", self.db):
            with _account_db() as conn:
                ensure_staff_mfa_schema(conn)
                conn.execute(
                    "INSERT INTO staff_mfa(user_id,encrypted_secret,status,created_at,expires_at) VALUES(?,?,?,?,?)",
                    (staff["id"], b"encrypted", "enabled", "2026-12-15", 9999999999),
                )
        with patch("app.main._current_user", return_value=staff), patch(
            "app.main._ACCOUNT_DB", self.db
        ), patch("app.main._staff_mfa_encryption_key", return_value="test-key"), patch(
            "app.main.decrypt_totp_secret", return_value="valid-secret"
        ), patch("app.main.mfa_status", return_value={"enabled": True, "pending": False}), patch(
            "app.main.session_has_recent_mfa", return_value=True
        ), patch.dict("os.environ", {"BHARATLEGAL_ADMIN_EMAILS": " USER@example.com "}):
            result = _require_staff(request_with_cookie("not-used"))
        self.assertEqual(result["role"], "admin")

    def test_staff_access_fails_closed_when_mfa_is_not_configured(self):
        staff = {"id": "staff-user", "email": "admin@example.com"}
        with patch("app.main._current_user", return_value=staff), patch.dict(
            "os.environ", {"BHARATLEGAL_ADMIN_EMAILS": "admin@example.com"}, clear=True
        ):
            with self.assertRaises(HTTPException) as caught:
                _require_staff(request_with_cookie("not-used"))
        self.assertEqual(caught.exception.status_code, 503)

    def test_staff_access_requires_recent_mfa_step_up(self):
        staff = self.user
        with patch("app.main._ACCOUNT_DB", self.db):
            with _account_db() as conn:
                ensure_staff_mfa_schema(conn)
                conn.execute(
                    "INSERT INTO staff_mfa(user_id,encrypted_secret,status,created_at,expires_at) VALUES(?,?,?,?,?)",
                    (staff["id"], b"encrypted", "enabled", "2026-12-15", 9999999999),
                )
        with patch("app.main._current_user", return_value=staff), patch(
            "app.main._ACCOUNT_DB", self.db
        ), patch("app.main._staff_mfa_encryption_key", return_value="test-key"), patch(
            "app.main.decrypt_totp_secret", return_value="valid-secret"
        ), patch("app.main.mfa_status", return_value={"enabled": True, "pending": False}), patch(
            "app.main.session_has_recent_mfa", return_value=False
        ), patch.dict("os.environ", {"BHARATLEGAL_ADMIN_EMAILS": "user@example.com"}):
            with self.assertRaises(HTTPException) as caught:
                _require_staff(request_with_cookie("not-used"))
        self.assertEqual(caught.exception.status_code, 403)
        self.assertEqual(caught.exception.detail["code"], "STAFF_MFA_STEP_UP_REQUIRED")

    def test_staff_mfa_step_up_rotates_session_and_preserves_original_expiry(self):
        from app.main import _rotate_staff_mfa_session
        old_token = "pre-step-up-session-token"
        expires_at = int(time.time()) + 3600
        self._insert_session(old_token, expires_at)
        response = Response()
        with patch("app.main._ACCOUNT_DB", self.db):
            with _account_db() as conn:
                rotated = _rotate_staff_mfa_session(
                    conn, old_token, self.user["id"], response, now=int(time.time())
                )
            self.assertTrue(rotated)
            with _account_db() as conn:
                old_count = conn.execute(
                    "SELECT COUNT(*) FROM sessions WHERE token_hash=?",
                    (hashlib.sha256(old_token.encode()).hexdigest(),),
                ).fetchone()[0]
                rows = conn.execute(
                    "SELECT token_hash,expires_at,mfa_verified_until FROM sessions WHERE user_id=?",
                    (self.user["id"],),
                ).fetchall()
        self.assertEqual(old_count, 0)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["expires_at"], expires_at)
        self.assertGreater(rows[0]["mfa_verified_until"], int(time.time()))
        cookie = response.headers.get("set-cookie", "")
        self.assertIn("httponly", cookie.lower())
        self.assertIn("secure", cookie.lower())
        self.assertIn("samesite=lax", cookie.lower())
        new_token = cookie.split(";", 1)[0].split("=", 1)[1]
        self.assertNotEqual(new_token, old_token)
        self.assertEqual(rows[0]["token_hash"], hashlib.sha256(new_token.encode()).hexdigest())

    def test_staff_mfa_session_rotation_fails_for_expired_or_unknown_session(self):
        from app.main import _rotate_staff_mfa_session
        response = Response()
        with patch("app.main._ACCOUNT_DB", self.db):
            with _account_db() as conn:
                self.assertFalse(_rotate_staff_mfa_session(
                    conn, "unknown-session", self.user["id"], response
                ))
        self.assertEqual(response.headers.get("set-cookie"), None)

    def test_new_session_uses_secure_cookie_and_stores_only_token_digest(self):
        from app.main import _new_session, _SESSION_COOKIE, _SESSION_TTL
        response = Response()
        with patch("app.main._ACCOUNT_DB", self.db), patch.dict(
            "os.environ", {"BHARATLEGAL_SESSION_SECRET": "s" * 40}
        ):
            _new_session(self.user["id"], response)
            cookie = response.headers.get("set-cookie", "")
            self.assertIn(f"{_SESSION_COOKIE}=", cookie)
            self.assertIn("httponly", cookie.lower())
            self.assertIn("secure", cookie.lower())
            self.assertIn("samesite=lax", cookie.lower())
            token = cookie.split(";", 1)[0].split("=", 1)[1]
            self.assertGreaterEqual(len(token), 48)
            with _account_db() as conn:
                rows = conn.execute("SELECT token_hash,expires_at FROM sessions WHERE user_id=?", (self.user["id"],)).fetchall()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["token_hash"], hashlib.sha256(token.encode()).hexdigest())
        self.assertNotEqual(rows[0]["token_hash"], token)
        self.assertGreaterEqual(rows[0]["expires_at"], int(time.time()) + _SESSION_TTL - 5)


if __name__ == "__main__":
    unittest.main()
