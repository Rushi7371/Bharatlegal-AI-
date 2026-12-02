import unittest
from app.nanded_police_stations import search_nanded_police_stations

class NandedPoliceDirectoryTests(unittest.TestCase):
    def test_directory_count(self):
        self.assertEqual(search_nanded_police_stations()["count"], 36)
    def test_search(self):
        result = search_nanded_police_stations("Kinwat")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["published_contact"], "9518773302")
    def test_empty_query_returns_all(self):
        self.assertEqual(len(search_nanded_police_stations("")["records"]), 36)

if __name__ == "__main__":
    unittest.main()
