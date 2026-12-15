"""Request-context regression tests for privacy administrator authentication."""
import os
import unittest
from unittest.mock import patch

from fastapi import HTTPException
from starlette.requests import Request

from app.main import _privacy_admin_authorized


def request_with_admin_token(token=None):
    headers = []
    if token is not None:
        headers.append((b"x-bharatlegal-admin-token", token.encode("utf-8")))
    return Request({
        "type": "http", "method": "GET", "path": "/api/privacy/admin/requests",
        "headers": headers, "query_string": b"",
        "server": ("test", 443), "client": ("127.0.0.1", 1234),
        "scheme": "https",
    })


class PrivacyAdminAuthenticationTests(unittest.TestCase):
    def test_missing_configured_token_fails_closed(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(HTTPException) as caught:
                _privacy_admin_authorized(request_with_admin_token("x" * 40))
        self.assertEqual(caught.exception.status_code, 401)

    def test_short_configured_token_fails_closed(self):
        with patch.dict(os.environ, {"BHARATLEGAL_PRIVACY_ADMIN_TOKEN": "short"}):
            with self.assertRaises(HTTPException) as caught:
                _privacy_admin_authorized(request_with_admin_token("short"))
        self.assertEqual(caught.exception.status_code, 401)

    def test_missing_supplied_token_fails_closed(self):
        with patch.dict(os.environ, {"BHARATLEGAL_PRIVACY_ADMIN_TOKEN": "c" * 40}):
            with self.assertRaises(HTTPException) as caught:
                _privacy_admin_authorized(request_with_admin_token())
        self.assertEqual(caught.exception.status_code, 401)

    def test_wrong_token_fails_closed(self):
        with patch.dict(os.environ, {"BHARATLEGAL_PRIVACY_ADMIN_TOKEN": "c" * 40}):
            with self.assertRaises(HTTPException) as caught:
                _privacy_admin_authorized(request_with_admin_token("w" * 40))
        self.assertEqual(caught.exception.status_code, 401)

    def test_valid_token_resolves_configured_operator_identity(self):
        with patch.dict(os.environ, {
            "BHARATLEGAL_PRIVACY_ADMIN_TOKEN": "c" * 40,
            "BHARATLEGAL_PRIVACY_ADMIN_ID": "privacy-operator-test",
        }):
            self.assertEqual(
                _privacy_admin_authorized(request_with_admin_token("c" * 40)),
                "privacy-operator-test",
            )

    def test_valid_token_uses_default_operator_identity_when_unset(self):
        with patch.dict(os.environ, {"BHARATLEGAL_PRIVACY_ADMIN_TOKEN": "c" * 40}, clear=True):
            self.assertEqual(
                _privacy_admin_authorized(request_with_admin_token("c" * 40)),
                "configured-privacy-operator",
            )


if __name__ == "__main__":
    unittest.main()
