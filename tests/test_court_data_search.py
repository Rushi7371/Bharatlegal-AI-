import unittest

from app.court_data.search import CASE_SEARCH_SQL, validate_limit

class SearchQueryTests(unittest.TestCase):
    def test_case_search_uses_normalised_number_column(self):
        self.assertIn("case_number_normalised", CASE_SEARCH_SQL)
        self.assertNotIn("case_number ILIKE", CASE_SEARCH_SQL)

    def test_limit_is_capped(self):
        self.assertEqual(validate_limit(500), 100)
        self.assertEqual(validate_limit(10, maximum=20), 10)

    def test_invalid_limit_values_rejected(self):
        for value in (0, -1, True, 1.5, "10"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_limit(value)

    def test_invalid_maximum_rejected(self):
        for value in (0, -1, True, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_limit(10, maximum=value)

if __name__ == "__main__":
    unittest.main()
