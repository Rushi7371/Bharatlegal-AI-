import unittest
from pathlib import Path
from starlette.routing import NoMatchFound

from app.main import app, connect_issue_preparation_page, connect_page


class ConnectPreviewRouteTests(unittest.TestCase):
    def test_connect_pages_are_registered_without_public_submission_routes(self):
        self.assertEqual(str(app.url_path_for("connect_page")), "/connect")
        self.assertEqual(str(app.url_path_for("connect_issue_preparation_page")), "/connect/prepare")
        for route_name in ("connect_applications", "connect_profiles", "connect_referrals"):
            with self.assertRaises(NoMatchFound):
                app.url_path_for(route_name)

    def test_connect_pages_serve_the_expected_static_files(self):
        landing = connect_page()
        preparation = connect_issue_preparation_page()
        self.assertEqual(Path(landing.path).name, "connect.html")
        self.assertEqual(Path(preparation.path).name, "connect-issue-prep.html")
        self.assertTrue(Path(landing.path).is_file())
        self.assertTrue(Path(preparation.path).is_file())

    def test_preparation_tool_is_local_only_and_warns_against_sensitive_data(self):
        page = Path(connect_issue_preparation_page().path).read_text(encoding="utf-8")
        self.assertIn("Nothing is sent to BharatLegal servers", page)
        self.assertIn("Aadhaar/PAN", page)
        self.assertIn("URL.createObjectURL", page)
        self.assertNotIn("fetch(", page)
        self.assertNotIn("XMLHttpRequest", page)


if __name__ == "__main__":
    unittest.main()
