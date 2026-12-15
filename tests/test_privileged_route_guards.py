"""Static regression checks for privileged HTTP route authorization.

These checks complement request-level MFA and privacy-admin authentication tests:
they make newly added privileged routes fail CI if their guard is omitted.
"""
import ast
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "app" / "main.py"


def _route_metadata(tree):
    routes = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for decorator in node.decorator_list:
            if not isinstance(decorator, ast.Call):
                continue
            func = decorator.func
            if not isinstance(func, ast.Attribute) or not isinstance(func.value, ast.Name):
                continue
            if func.value.id != "app" or func.attr not in {"get", "post", "put", "patch", "delete"}:
                continue
            if not decorator.args or not isinstance(decorator.args[0], ast.Constant):
                continue
            routes.append((decorator.args[0].value, node))
    return routes


def _called_names(node):
    return {
        call.func.id if isinstance(call.func, ast.Name)
        else call.func.attr if isinstance(call.func, ast.Attribute)
        else ""
        for call in ast.walk(node) if isinstance(call, ast.Call)
    }


class PrivilegedRouteGuardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = MAIN.read_text(encoding="utf-8")
        cls.tree = ast.parse(cls.source)
        cls.routes = _route_metadata(cls.tree)

    def test_every_privacy_admin_api_route_uses_the_admin_token_guard(self):
        protected = [
            (path, node) for path, node in self.routes
            if path.startswith("/api/privacy/admin/")
        ]
        self.assertGreaterEqual(len(protected), 10)
        for path, node in protected:
            with self.subTest(path=path):
                self.assertIn("_privacy_admin_authorized", _called_names(node))

    def test_every_staff_mfa_api_route_checks_the_server_staff_allowlist(self):
        protected = [
            (path, node) for path, node in self.routes
            if path.startswith("/api/account/staff-mfa/")
        ]
        self.assertGreaterEqual(len(protected), 4)
        for path, node in protected:
            with self.subTest(path=path):
                calls = _called_names(node)
                self.assertTrue(
                    "_require_staff" in calls or "_configured_account_role" in calls
                )

    def test_every_staff_mfa_api_route_is_rate_limited(self):
        protected = [
            (path, node) for path, node in self.routes
            if path.startswith("/api/account/staff-mfa/")
        ]
        self.assertGreaterEqual(len(protected), 4)
        for path, node in protected:
            with self.subTest(path=path):
                self.assertIn("_account_rate_limit", _called_names(node))

    def test_advocate_staff_workspace_requires_staff_step_up(self):
        matches = [
            node for path, node in self.routes
            if path == "/api/advocate/verification/staff"
        ]
        self.assertEqual(len(matches), 1)
        self.assertIn("_require_staff", _called_names(matches[0]))

    def test_privacy_admin_token_uses_minimum_length_and_constant_time_compare(self):
        function = next(
            node for node in self.tree.body
            if isinstance(node, ast.FunctionDef)
            and node.name == "_privacy_admin_authorized"
        )
        calls = _called_names(function)
        self.assertIn("compare_digest", calls)
        self.assertIn("len", calls)
        self.assertIn("HTTPException", calls)


if __name__ == "__main__":
    unittest.main()
