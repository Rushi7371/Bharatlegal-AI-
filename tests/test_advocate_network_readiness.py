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


if __name__ == "__main__":
    unittest.main()
