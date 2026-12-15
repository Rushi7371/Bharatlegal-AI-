"""Regression tests for same-origin protection on unsafe HTTP methods."""
import asyncio
import unittest
from unittest.mock import patch

from starlette.responses import Response
from starlette.requests import Request

from app.csrf_protection import SameOriginCsrfMiddleware, request_origin_allowed


def make_request(headers=(), scheme="https", server=("bharatlegal.example", 443), method="POST"):
    return Request({
        "type": "http", "method": method, "path": "/api/account/logout",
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

    def test_duplicate_origin_headers_are_rejected(self):
        request = make_request([
            (b"origin", b"https://bharatlegal.example"),
            (b"origin", b"https://attacker.example"),
        ])
        self.assertFalse(request_origin_allowed(request))

    def test_duplicate_referer_headers_are_rejected(self):
        request = make_request([
            (b"referer", b"https://bharatlegal.example/account"),
            (b"referer", b"https://attacker.example/form"),
        ])
        self.assertFalse(request_origin_allowed(request))

    def test_wrong_scheme_or_port_is_rejected(self):
        wrong_scheme = make_request([(b"origin", b"http://bharatlegal.example")])
        wrong_port = make_request([(b"origin", b"https://bharatlegal.example:444")])
        self.assertFalse(request_origin_allowed(wrong_scheme))
        self.assertFalse(request_origin_allowed(wrong_port))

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
        middleware = SameOriginCsrfMiddleware(lambda scope, receive, send: None)
        request = make_request([(b"origin", b"https://attacker.example")])
        reached_route = []

        async def call_next(_request):
            reached_route.append(True)
            return Response("route reached")

        response = asyncio.run(middleware.dispatch(request, call_next))
        self.assertEqual(response.status_code, 403)
        self.assertFalse(reached_route)

    def test_middleware_allows_same_origin_request_to_reach_route(self):
        middleware = SameOriginCsrfMiddleware(lambda scope, receive, send: None)
        request = make_request([(b"origin", b"https://bharatlegal.example")])
        reached_route = []

        async def call_next(_request):
            reached_route.append(True)
            return Response("route reached")

        response = asyncio.run(middleware.dispatch(request, call_next))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(reached_route)

    def test_cookie_authenticated_mutation_requires_origin_metadata(self):
        middleware = SameOriginCsrfMiddleware(lambda scope, receive, send: None)
        request = make_request([(b"cookie", b"bharatlegal_session=session-token")])
        reached_route = []

        async def call_next(_request):
            reached_route.append(True)
            return Response("route reached")

        response = asyncio.run(middleware.dispatch(request, call_next))
        self.assertEqual(response.status_code, 403)
        self.assertFalse(reached_route)

    def test_safe_get_request_is_not_blocked_by_origin_middleware(self):
        middleware = SameOriginCsrfMiddleware(lambda scope, receive, send: None)
        request = make_request([(b"origin", b"https://attacker.example")], method="GET")
        reached_route = []

        async def call_next(_request):
            reached_route.append(True)
            return Response("route reached")

        response = asyncio.run(middleware.dispatch(request, call_next))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(reached_route)


if __name__ == "__main__":
    unittest.main()
