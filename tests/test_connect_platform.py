import unittest
from pathlib import Path

from app.main import app


ROOT = Path(__file__).resolve().parents[1]


class ConnectPlatformTests(unittest.TestCase):
    def test_connect_routes_are_registered(self):
        routes = {
            (method, route.path)
            for route in app.routes
            for method in (getattr(route, "methods", None) or set())
        }
        self.assertIn(("GET", "/connect"), routes)
        self.assertIn(("GET", "/connect/prepare"), routes)

    def test_connect_pages_exist_and_are_mobile_first(self):
        landing = (ROOT / "static" / "connect" / "index.html").read_text()
        preparation = (ROOT / "static" / "connect" / "prepare" / "index.html").read_text()
        self.assertIn('name="viewport"', landing)
        self.assertIn('name="viewport"', preparation)
        self.assertIn("Private advocate profile draft", landing)
        self.assertIn("Organise your legal issue.", preparation)

    def test_profile_and_issue_tools_do_not_submit_personal_data(self):
        landing = (ROOT / "static" / "connect" / "index.html").read_text()
        preparation = (ROOT / "static" / "connect" / "prepare" / "index.html").read_text()
        for page in (landing.lower(), preparation.lower()):
            self.assertNotIn("fetch(", page)
            self.assertNotIn("xmlhttprequest", page)
        self.assertIn("nothing entered in the builder is sent to bharatlegal servers", landing.lower())
        self.assertIn("document.getElementById", landing)
        self.assertIn("addEventListener", landing)
        self.assertIn("URL.createObjectURL", landing)


if __name__ == "__main__":
    unittest.main()
