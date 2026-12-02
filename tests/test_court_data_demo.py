import unittest

from scripts.demo_court_data_search import build_index, search_cases

class CourtDataDemoTests(unittest.TestCase):
    def test_fixture_index_is_explicitly_synthetic_and_source_scoped(self):
        records = build_index()
        self.assertEqual(len(records), 3)
        self.assertTrue(all(row["source"]["source_id"] == "demo-fixtures" for row in records))
        self.assertTrue(all(row["source"]["source_url"].endswith("fixture-data") for row in records))

    def test_case_number_search_is_case_and_whitespace_insensitive(self):
        results = search_cases("  wp   101/2025 ")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["case_number"], "WP 101/2025")

    def test_cnr_search(self):
        results = search_cases("DEMO-MH-2024-0002")
        self.assertEqual(results[0]["case_number"], "CRA 22/2024")

    def test_empty_query_rejected(self):
        with self.assertRaises(ValueError):
            search_cases(" ")

if __name__ == "__main__":
    unittest.main()
