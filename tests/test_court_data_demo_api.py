import unittest
from fastapi import HTTPException

from app.court_data.demo_api import demo_search


class CourtDataDemoApiTests(unittest.TestCase):
    def test_response_is_explicitly_demo_only(self):
        result = demo_search("WP 101/2025", limit=10)
        self.assertEqual(result["mode"], "synthetic_demo")
        self.assertTrue(result["demo_only"])
        self.assertFalse(result["official_data"])
        self.assertFalse(result["live_search"])
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["results"][0]["source_id"], "demo-fixtures")

    def test_limit_is_applied(self):
        result = demo_search("202", limit=1)
        self.assertLessEqual(result["count"], 1)

    def test_blank_query_is_returned_as_validation_error(self):
        with self.assertRaises(HTTPException) as caught:
            demo_search("   ")
        self.assertEqual(caught.exception.status_code, 422)

    def test_no_match_returns_empty_result(self):
        result = demo_search("NOT-A-REAL-CASE", limit=5)
        self.assertEqual(result["count"], 0)
        self.assertEqual(result["results"], [])


if __name__ == "__main__":
    unittest.main()
