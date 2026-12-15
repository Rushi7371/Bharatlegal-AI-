import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class AdvocateNetworkReadinessTests(unittest.TestCase):
    def test_standalone_page_and_workspace_entry_exist(self):
        page = (ROOT / "static" / "advocate-network.html").read_text()
        index = (ROOT / "static" / "index.html").read_text()
        main = (ROOT / "app" / "main.py").read_text()
        self.assertIn("location.href='/advocate-network'", index)
        self.assertIn('@app.get("/advocate-network"', main)
        self.assertIn("Not open for public listings or hiring yet", page)
        self.assertIn("Verification before any profile can go live", page)

    def test_page_keeps_marketplace_actions_disabled_and_explains_rule_36(self):
        page = (ROOT / "static" / "advocate-network.html").read_text()
        self.assertIn("Rule 36", page)
        self.assertIn("9 August 2024", page)
        self.assertIn("No public profile is created at this stage", page)
        self.assertIn("must be reviewed by qualified Indian legal counsel", page)
        self.assertNotIn("<form", page.lower())
        self.assertNotIn('type="submit"', page.lower())


    def test_connect_exposes_client_and_advocate_local_preparation_tabs(self):
        page = (ROOT / "static" / "advocate-network.html").read_text()
        for element_id in (
            "clientTab", "advocateTab", "clientPanel", "advocatePanel",
            "buildBrief", "downloadBrief", "clearBrief", "briefPreview",
            "buildAdvocate", "downloadAdvocate", "clearAdvocate",
        ):
            self.assertIn(f'id="{element_id}"', page)
        self.assertIn("aria-selected", page)
        self.assertIn("role=\"tabpanel\"", page)
        self.assertIn("BHARATLEGAL CONNECT — PRIVATE MATTER PREPARATION", page)
        self.assertIn("BHARATLEGAL CONNECT — PRIVATE ADVOCATE INFORMATION SHEET", page)

    def test_connect_drafts_are_browser_local_and_clearable(self):
        page = (ROOT / "static" / "advocate-network.html").read_text()
        self.assertIn("Nothing is submitted to BharatLegal servers", page)
        self.assertIn("Nothing has been submitted", page)
        self.assertIn("Nothing was transmitted", page)
        self.assertIn("URL.createObjectURL", page)
        self.assertIn("clearBrief", page)
        self.assertIn("clearAdvocate", page)
        self.assertNotIn("fetch(", page)
        self.assertNotIn("XMLHttpRequest", page)
        self.assertNotIn("sendBeacon", page)

    def test_verification_desk_is_non_persistent_demo_only(self):
        page = (ROOT / "static" / "advocate-verification-desk.html").read_text()
        workspace = (ROOT / "static" / "workspace.html").read_text()
        main = (ROOT / "app" / "main.py").read_text()
        self.assertIn('href="/advocate-verification-desk"', workspace)
        self.assertIn('@app.get("/advocate-verification-desk"', main)
        self.assertIn("does not accept applications", page)
        self.assertIn("not saved or transmitted", page)
        self.assertIn("do not enter names, enrolment numbers", page)
        self.assertIn("State Bar Council source", page)
        self.assertNotIn("<form", page.lower())

    def test_staff_roles_are_server_allowlisted_and_staff_route_is_gated(self):
        main = (ROOT / "app" / "main.py").read_text()
        self.assertIn("BHARATLEGAL_ADMIN_EMAILS", main)
        self.assertIn("BHARATLEGAL_ADVOCATE_REVIEWER_EMAILS", main)
        self.assertIn("def _require_staff", main)
        self.assertIn('@app.get("/api/advocate/verification/staff")', main)
        self.assertIn('staff = _require_staff(request)', main)
        self.assertIn('"records_enabled": False', main)
        self.assertNotIn("role: str =", main)


if __name__ == "__main__":
    unittest.main()
