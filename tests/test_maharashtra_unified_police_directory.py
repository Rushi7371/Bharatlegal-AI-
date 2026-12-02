import unittest

from app.main import police_fir_maharashtra_directory


class MaharashtraUnifiedPoliceDirectoryTests(unittest.TestCase):
    def test_returns_unified_district_directory(self):
        result = police_fir_maharashtra_directory()
        self.assertEqual(result["jurisdiction"], "Maharashtra")
        self.assertEqual(result["datasets_searched"], 23)
        self.assertGreater(result["count"], 0)
        self.assertTrue(result["source_urls"])
        self.assertTrue(result["dataset_notices"])

    def test_station_query_filters_results(self):
        result = police_fir_maharashtra_directory(q="Buldhana City")
        self.assertGreater(result["count"], 0)
        self.assertTrue(any(item.get("name") == "Buldhana City" for item in result["records"]))

    def test_district_filter_is_applied(self):
        result = police_fir_maharashtra_directory(district="Washim")
        self.assertGreater(result["count"], 0)
        self.assertTrue(all("washim" in str(item.get("district", item.get("dataset", ""))).casefold()
                            for item in result["records"]))

    def test_query_length_is_limited(self):
        with self.assertRaises(Exception):
            police_fir_maharashtra_directory(q="x" * 101)


if __name__ == "__main__":
    unittest.main()
