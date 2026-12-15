"""API diagnostics and route-contract regression tests.

These tests call diagnostic handlers directly: no external provider requests,
paid AI calls, document uploads, or production data access are performed.
"""
import asyncio
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from starlette.requests import Request
from starlette.responses import Response

from app.main import app, baseline_security_headers, cookie_session_csrf_guard, storage_health, health, court_data_status, court_directory_status
from app.bhashini import bhashini_status, router as bhashini_router


class ApiDiagnosticsContractTests(unittest.TestCase):
    def _csrf_request(self, method="POST", headers=None):
        values = [(b"host", b"testserver"), (b"cookie", b"bharatlegal_session=test-session")]
        values.extend(headers or [])
        return Request({
            "type": "http",
            "http_version": "1.1",
            "method": method,
            "scheme": "https",
            "path": "/api/matters",
            "raw_path": b"/api/matters",
            "query_string": b"",
            "headers": values,
            "server": ("testserver", 443),
            "client": ("127.0.0.1", 12345),
        })

    def test_cookie_authenticated_write_rejects_cross_origin_request(self):
        request = self._csrf_request(headers=[(b"origin", b"https://attacker.example")])

        async def invoke():
            async def call_next(_request):
                return Response("unexpected")
            return await cookie_session_csrf_guard(request, call_next)

        response = asyncio.run(invoke())
        self.assertEqual(response.status_code, 403)
        self.assertIn(b"CSRF_ORIGIN_REJECTED", response.body)

    def test_cookie_authenticated_write_rejects_missing_origin_and_referer(self):
        request = self._csrf_request()

        async def invoke():
            async def call_next(_request):
                return Response("unexpected")
            return await cookie_session_csrf_guard(request, call_next)

        response = asyncio.run(invoke())
        self.assertEqual(response.status_code, 403)

    def test_all_unsafe_methods_require_same_origin_for_cookie_sessions(self):
        for method in ("PUT", "PATCH", "DELETE"):
            with self.subTest(method=method):
                request = self._csrf_request(method=method)

                async def invoke():
                    async def call_next(_request):
                        return Response("unexpected")
                    return await cookie_session_csrf_guard(request, call_next)

                response = asyncio.run(invoke())
                self.assertEqual(response.status_code, 403)

    def test_non_api_cookie_write_is_outside_api_csrf_scope(self):
        request = self._csrf_request()
        request.scope["path"] = "/classic"

        async def invoke():
            async def call_next(_request):
                return Response("non-api route")
            return await cookie_session_csrf_guard(request, call_next)

        response = asyncio.run(invoke())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.body, b"non-api route")

    def test_cookie_authenticated_write_accepts_same_origin(self):
        request = self._csrf_request(headers=[(b"origin", b"https://testserver")])

        async def invoke():
            async def call_next(_request):
                return Response("accepted")
            return await cookie_session_csrf_guard(request, call_next)

        response = asyncio.run(invoke())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.body, b"accepted")

    def test_non_cookie_api_client_is_not_blocked_by_csrf_guard(self):
        request = Request({
            "type": "http",
            "http_version": "1.1",
            "method": "POST",
            "scheme": "https",
            "path": "/api/matters",
            "raw_path": b"/api/matters",
            "query_string": b"",
            "headers": [(b"host", b"testserver")],
            "server": ("testserver", 443),
            "client": ("127.0.0.1", 12345),
        })

        async def invoke():
            async def call_next(_request):
                return Response("non-cookie client")
            return await cookie_session_csrf_guard(request, call_next)

        response = asyncio.run(invoke())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.body, b"non-cookie client")

    def test_cookie_authenticated_write_accepts_same_origin_referer_fallback(self):
        request = self._csrf_request(headers=[(b"referer", b"https://testserver/legal/workspace")])

        async def invoke():
            async def call_next(_request):
                return Response("accepted")
            return await cookie_session_csrf_guard(request, call_next)

        response = asyncio.run(invoke())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.body, b"accepted")

    def test_cookie_authenticated_write_rejects_invalid_origin_even_with_valid_referer(self):
        request = self._csrf_request(headers=[
            (b"origin", b"null"),
            (b"referer", b"https://testserver/legal/workspace"),
        ])

        async def invoke():
            async def call_next(_request):
                return Response("unexpected")
            return await cookie_session_csrf_guard(request, call_next)

        response = asyncio.run(invoke())
        self.assertEqual(response.status_code, 403)

    def test_cookie_authenticated_write_rejects_foreign_referer(self):
        request = self._csrf_request(headers=[(b"referer", b"https://attacker.example/form")])

        async def invoke():
            async def call_next(_request):
                return Response("unexpected")
            return await cookie_session_csrf_guard(request, call_next)

        response = asyncio.run(invoke())
        self.assertEqual(response.status_code, 403)

    def test_safe_read_is_not_blocked_by_csrf_guard(self):
        request = self._csrf_request(method="GET")

        async def invoke():
            async def call_next(_request):
                return Response("read")
            return await cookie_session_csrf_guard(request, call_next)

        response = asyncio.run(invoke())
        self.assertEqual(response.status_code, 200)

    def test_baseline_browser_security_headers_are_present(self):
        scope = {
            "type": "http",
            "http_version": "1.1",
            "method": "GET",
            "scheme": "https",
            "path": "/api/health",
            "raw_path": b"/api/health",
            "query_string": b"",
            "headers": [(b"host", b"testserver")],
            "server": ("testserver", 443),
            "client": ("127.0.0.1", 12345),
        }
        request = Request(scope)

        async def invoke_middleware():
            async def call_next(_request):
                return Response("ok")

            return await baseline_security_headers(request, call_next)

        response = asyncio.run(invoke_middleware())
        self.assertEqual(response.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(response.headers.get("X-Frame-Options"), "DENY")
        self.assertEqual(response.headers.get("Referrer-Policy"), "strict-origin-when-cross-origin")
        self.assertEqual(
            response.headers.get("Permissions-Policy"),
            "camera=(), microphone=(), geolocation=()",
        )
        self.assertEqual(
            response.headers.get("Strict-Transport-Security"),
            "max-age=31536000",
        )

    def test_expected_diagnostic_routes_are_registered(self):
        routes = {
            (method, route.path)
            for route in app.routes
            for method in (getattr(route, "methods", None) or set())
        }
        expected = {
            ("GET", "/api/health"),
            ("GET", "/api/system/storage-health"),
            ("GET", "/api/bhashini/status"),
            ("GET", "/api/courts/data-status"),
            ("GET", "/api/courts/structure/status"),
        }
        # Check the router contract directly; app-level mount ordering is tested separately.
        bhashini_routes = {
            (method, route.path)
            for route in bhashini_router.routes
            for method in (getattr(route, "methods", None) or set())
        }
        expected_bhashini = {("GET", "/api/bhashini/status")}
        self.assertTrue(expected_bhashini.issubset(bhashini_routes), expected_bhashini - bhashini_routes)
        expected.remove(("GET", "/api/bhashini/status"))
        self.assertTrue(expected.issubset(routes), expected - routes)

    def test_storage_health_reports_persistent_writable_directory_without_exposing_paths(self):
        with tempfile.TemporaryDirectory() as root:
            root_path = Path(root)
            db_path = root_path / "accounts.sqlite3"
            with patch("app.main._ACCOUNT_DB", db_path), patch(
                "app.main._PERSISTENT_DATA_DIR", root_path
            ):
                result = storage_health()

        self.assertTrue(result["ok"])
        self.assertTrue(result["database_on_persistent_volume"])
        self.assertFalse(result["database_file_exists"])
        self.assertTrue(result["database_directory_exists"])
        self.assertTrue(result["database_directory_writable"])
        self.assertNotIn("database_path", result)
        self.assertNotIn(str(root_path), repr(result))

    def test_storage_health_fails_when_database_is_outside_persistent_mount(self):
        with tempfile.TemporaryDirectory() as root:
            root_path = Path(root)
            db_path = root_path / "accounts.sqlite3"
            mount_path = root_path / "persistent"
            mount_path.mkdir()
            with patch("app.main._ACCOUNT_DB", db_path), patch(
                "app.main._PERSISTENT_DATA_DIR", mount_path
            ):
                result = storage_health()

        self.assertFalse(result["ok"])
        self.assertFalse(result["database_on_persistent_volume"])

    def test_bhashini_status_is_unconfigured_and_disabled_without_all_credentials(self):
        with patch.dict(os.environ, {
            "BHASHINI_USER_ID": "user",
            "BHASHINI_API_KEY": "key",
            "BHASHINI_PIPELINE_ID": "",
            "BHASHINI_ENABLED": "true",
        }, clear=True):
            result = bhashini_status()

        self.assertEqual(result["provider"], "BHASHINI")
        self.assertFalse(result["configured"])
        self.assertFalse(result["enabled"])
        self.assertEqual(result["supported_languages"], ["English", "Hindi", "Marathi"])
        self.assertNotIn("key", repr(result))

    def test_bhashini_enabled_requires_all_credentials_and_explicit_flag(self):
        env = {
            "BHASHINI_USER_ID": "user",
            "BHASHINI_API_KEY": "key",
            "BHASHINI_PIPELINE_ID": "pipeline",
            "BHASHINI_ENABLED": "true",
        }
        with patch.dict(os.environ, env, clear=True):
            result = bhashini_status()

        self.assertTrue(result["configured"])
        self.assertTrue(result["enabled"])
        self.assertNotIn("user", repr(result))
        # The explanatory note may mention pipeline IDs; the secret value must not be returned.
        self.assertNotIn("pipeline", result)
        self.assertNotIn("pipeline_id", result)

    def test_bhashini_credentials_alone_do_not_enable_provider(self):
        env = {
            "BHASHINI_USER_ID": "user",
            "BHASHINI_API_KEY": "key",
            "BHASHINI_PIPELINE_ID": "pipeline",
            "BHASHINI_ENABLED": "false",
        }
        with patch.dict(os.environ, env, clear=True):
            result = bhashini_status()

        self.assertTrue(result["configured"])
        self.assertFalse(result["enabled"])

    def test_court_provider_status_discloses_third_party_provider_and_not_token(self):
        token = "test-partner-token-not-for-output"
        with patch.dict(os.environ, {"ECOURTSINDIA_PARTNER_API_KEY": token}, clear=True):
            data_status = court_data_status()
            structure_status = court_directory_status()

        self.assertTrue(data_status["configured"])
        self.assertEqual(data_status["provider"], "eCourtsIndia partner API")
        self.assertIn("not a Government of India API", data_status["provider_type"])
        self.assertTrue(structure_status["configured"])
        self.assertIn("not a Government of India API", structure_status["provider_type"])
        self.assertNotIn(token, repr(data_status))
        self.assertNotIn(token, repr(structure_status))

    def test_court_provider_status_is_unconfigured_without_partner_token(self):
        with patch.dict(os.environ, {}, clear=True):
            data_status = court_data_status()
            structure_status = court_directory_status()

        self.assertFalse(data_status["configured"])
        self.assertFalse(structure_status["configured"])

    def test_health_reports_configuration_presence_not_live_connectivity(self):
        with patch.dict(os.environ, {
            "GEMINI_API_KEY": "test-gemini-key",
            "GEMINI_MODEL": "test-model",
            "OPENAI_API_KEY": "",
        }, clear=True):
            result = health()

        self.assertTrue(result["ai_connected"])
        self.assertEqual(result["provider"], "Gemini")
        self.assertEqual(result["model"], "test-model")
        self.assertNotIn("test-gemini-key", repr(result))


if __name__ == "__main__":
    unittest.main()
