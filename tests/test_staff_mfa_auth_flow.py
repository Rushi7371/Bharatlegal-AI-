"""End-to-end staff MFA enrollment and session step-up tests."""
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from cryptography.fernet import Fernet
from fastapi import HTTPException
from starlette.requests import Request
from starlette.responses import Response

from app.main import (
    StaffMfaCode,
    StaffMfaEnrollmentConfirmation,
    StaffMfaPassword,
    _account_db,
    _new_session,
    _password_digest,
    _require_staff,
    staff_mfa_enroll,
    staff_mfa_enroll_confirm,
    staff_mfa_verify,
)
from app.staff_mfa import totp_at


def request_with_cookie(token):
    return Request({
        "type": "http", "method": "POST", "path": "/api/account/staff-mfa",
        "headers": [(b"cookie", f"bharatlegal_session={token}".encode())],
        "query_string": b"", "server": ("test", 443),
        "client": ("127.0.0.1", 1234), "scheme": "https",
    })


class StaffMfaAuthFlowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "staff.sqlite3"
        self.key = Fernet.generate_key().decode("ascii")
        self.password = "StrongStaffPassword123"
        self.user = {"id": "staff-1", "email": "staff@example.com"}
        salt = b"0123456789abcdef"
        with patch("app.main._ACCOUNT_DB", self.db):
            with _account_db() as conn:
                conn.execute(
                    "INSERT INTO users(id,email,password_hash,password_salt,created_at) VALUES(?,?,?,?,?)",
                    (self.user["id"], self.user["email"],
                     _password_digest(self.password, salt), salt.hex(), "2026-12-15"),
                )
            response = Response()
            with patch.dict("os.environ", {"BHARATLEGAL_SESSION_SECRET": "s" * 40}):
                _new_session(self.user["id"], response)
            self.token = response.headers.get("set-cookie").split(";", 1)[0].split("=", 1)[1]

    def tearDown(self):
        self.temp.cleanup()

    def _env(self):
        return patch.dict("os.environ", {
            "BHARATLEGAL_ADMIN_EMAILS": self.user["email"],
            "BHARATLEGAL_STAFF_MFA_ENCRYPTION_KEY": self.key,
        })

    def test_password_reauthenticated_enrollment_confirms_and_unlocks_staff_session(self):
        request = request_with_cookie(self.token)
        with patch("app.main._ACCOUNT_DB", self.db), self._env():
            enrollment_response = Response()
            enrollment = staff_mfa_enroll(StaffMfaPassword(password=self.password), request, enrollment_response)
            self.assertEqual(enrollment_response.headers["Cache-Control"], "no-store, max-age=0")
            code = totp_at(enrollment["secret"], int(time.time()))
            confirmation_response = Response()
            confirmed = staff_mfa_enroll_confirm(StaffMfaEnrollmentConfirmation(password=self.password, code=code), request, confirmation_response)
            self.assertEqual(confirmation_response.headers["Cache-Control"], "no-store, max-age=0")
            self.assertTrue(confirmed["enabled"])
            self.assertEqual(len(confirmed["recovery_codes"]), 10)
            rotated_token = confirmation_response.headers["set-cookie"].split(";", 1)[0].split("=", 1)[1]
            rotated_request = request_with_cookie(rotated_token)
            with self.assertRaises(HTTPException):
                _require_staff(request)
            staff = _require_staff(rotated_request)
        self.assertEqual(staff["role"], "admin")

    def test_new_session_requires_step_up_and_single_use_recovery_code_unlocks_it(self):
        request = request_with_cookie(self.token)
        with patch("app.main._ACCOUNT_DB", self.db), self._env():
            enrollment = staff_mfa_enroll(StaffMfaPassword(password=self.password), request, Response())
            code = totp_at(enrollment["secret"], int(time.time()))
            enrollment_response = Response()
            confirmed = staff_mfa_enroll_confirm(StaffMfaEnrollmentConfirmation(password=self.password, code=code), request, enrollment_response)
            recovery = confirmed["recovery_codes"][0]
            enrolled_token = enrollment_response.headers["set-cookie"].split(";", 1)[0].split("=", 1)[1]
            with self.assertRaises(HTTPException):
                _require_staff(request_with_cookie(self.token))
            self.assertEqual(_require_staff(request_with_cookie(enrolled_token))["role"], "admin")

            other_response = Response()
            with patch.dict("os.environ", {"BHARATLEGAL_SESSION_SECRET": "s" * 40}):
                _new_session(self.user["id"], other_response)
            other_token = other_response.headers.get("set-cookie").split(";", 1)[0].split("=", 1)[1]
            other_request = request_with_cookie(other_token)

            with self.assertRaises(HTTPException) as caught:
                _require_staff(other_request)
            self.assertEqual(caught.exception.detail["code"], "STAFF_MFA_STEP_UP_REQUIRED")

            verify_response = Response()
            verified = staff_mfa_verify(StaffMfaCode(code=recovery), other_request, verify_response)
            self.assertTrue(verified["verified"])
            rotated_token = verify_response.headers["set-cookie"].split(";", 1)[0].split("=", 1)[1]
            with self.assertRaises(HTTPException):
                _require_staff(other_request)
            self.assertEqual(_require_staff(request_with_cookie(rotated_token))["role"], "admin")

            with self.assertRaises(HTTPException):
                staff_mfa_verify(StaffMfaCode(code=recovery), request_with_cookie(
                    self._new_session_token()
                ), Response())

    def _new_session_token(self):
        response = Response()
        with patch("app.main._ACCOUNT_DB", self.db), patch.dict(
            "os.environ", {"BHARATLEGAL_SESSION_SECRET": "s" * 40}
        ):
            _new_session(self.user["id"], response)
        return response.headers.get("set-cookie").split(";", 1)[0].split("=", 1)[1]

    def test_enrollment_requires_correct_password_and_staff_allowlist(self):
        request = request_with_cookie(self.token)
        with patch("app.main._ACCOUNT_DB", self.db), self._env():
            with self.assertRaises(HTTPException) as caught:
                staff_mfa_enroll(StaffMfaPassword(password="WrongPassword123"), request, Response())
        self.assertEqual(caught.exception.status_code, 401)

        with patch("app.main._ACCOUNT_DB", self.db), patch.dict(
            "os.environ", {"BHARATLEGAL_STAFF_MFA_ENCRYPTION_KEY": self.key}, clear=True
        ):
            with self.assertRaises(HTTPException) as caught:
                staff_mfa_enroll(StaffMfaPassword(password=self.password), request, Response())
        self.assertEqual(caught.exception.status_code, 403)

    def test_wrong_password_cannot_confirm_enrollment(self):
        request = request_with_cookie(self.token)
        with patch("app.main._ACCOUNT_DB", self.db), self._env():
            enrollment = staff_mfa_enroll(StaffMfaPassword(password=self.password), request, Response())
            code = totp_at(enrollment["secret"], int(time.time()))
            with self.assertRaises(HTTPException) as caught:
                staff_mfa_enroll_confirm(
                    StaffMfaEnrollmentConfirmation(password="WrongPassword123", code=code),
                    request, Response(),
                )
        self.assertEqual(caught.exception.status_code, 401)

    def test_invalid_dedicated_key_fails_closed(self):
        from app.main import _staff_mfa_encryption_key
        with patch.dict("os.environ", {"BHARATLEGAL_STAFF_MFA_ENCRYPTION_KEY": "not-a-fernet-key"}, clear=True):
            with self.assertRaises(HTTPException) as caught:
                _staff_mfa_encryption_key()
        self.assertEqual(caught.exception.status_code, 503)

    def test_missing_dedicated_key_fails_closed(self):
        request = request_with_cookie(self.token)
        with patch("app.main._ACCOUNT_DB", self.db), patch.dict(
            "os.environ", {"BHARATLEGAL_ADMIN_EMAILS": self.user["email"]}, clear=True
        ):
            with self.assertRaises(HTTPException) as caught:
                staff_mfa_enroll(StaffMfaPassword(password=self.password), request, Response())
        self.assertEqual(caught.exception.status_code, 503)


if __name__ == "__main__":
    unittest.main()
