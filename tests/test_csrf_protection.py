"""Regression tests for same-origin protection on unsafe HTTP methods."""
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from starlette.requests import Request

from app.csrf_protection import request_origin_allowed
from app.main import app


def make_request(headers=(), scheme="https", server=("bharatlegal.example", 443)):
    return Request({
        "type": "http", "method": "POST", "path": "/api/account/logout",
        "headers": list(headers), "query_string": b"",
        "server": server, "client": ("127.0.0.1", 1234), "scheme": scheme,
    })


class SameOriginCsrfTests(unittest.TestCase):
    def test_same_origin_header_is_accepted(self):
        request = make_request([(b"origin", b"https://bharatlegal.example")])
        self.assertTrue(request_origin_allowed(request))

    def test_cross_origin_header_is_rejected(self):
        request = make_request([(b"origin", b"https://attacker.example")])
        self.assertFalse(request_origin_allowed(request))

    def test_origin_null_is_rejected(self):
        request = make_request([(b"origin", b"null")])
        self.assertFalse(request_origin_allowed(request))

    def test_referer_is_checked_when_origin_is_absent(self):
        same = make_request([(b"referer", b"https://bharatlegal.example/account")])
        cross = make_request([(b"referer", b"https://attacker.example/form")])
        self.assertTrue(request_origin_allowed(same))
        self.assertFalse(request_origin_allowed(cross))

    def test_configured_trusted_origin_supports_canonical_domain_behind_proxy(self):
        request = make_request(
            [(b"origin", b"https://app.bharatlegal.ai")],
            scheme="http", server=("internal-service", 8080),
        )
        with patch.dict("os.environ", {
            "BHARATLEGAL_TRUSTED_ORIGINS": "https://app.bharatlegal.ai, https://www.bharatlegal.ai"
        }):
            self.assertTrue(request_origin_allowed(request))

    def test_missing_browser_origin_metadata_remains_compatible(self):
        self.assertTrue(request_origin_allowed(make_request()))

    def test_middleware_blocks_cross_origin_state_change_before_route_execution(self):
        client = TestClient(app)
        response = client.post(
            "/api/account/logout",
            headers={"Origin": "https://attacker.example"},
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["detail"]["code"], "CSRF_ORIGIN_REJECTED")

    def test_middleware_allows_same_origin_request_to_reach_route(self):
        client = TestClient(app)
        response = client.post(
            "/api/account/logout",
            headers={"Origin": "http://testserver"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["ok"])


if __name__ == "__main__":
    unittest.main()
