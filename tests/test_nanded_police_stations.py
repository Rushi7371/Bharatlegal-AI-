import unittest
from app.nanded_police_stations import search_nanded_police_stations

class NandedPoliceDirectoryTests(unittest.TestCase):
    def test_official_directory_count(self):
        result = search_nanded_police_stations()
        self.assertEqual(result["count"], 36)
        self.assertEqual(result["published_directory_entries"], 36)
    def test_search_and_contact(self):
        result = search_nanded_police_stations("Kinwat")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["published_contact"], "9518773302")
    def test_no_match(self):
        self.assertEqual(search_nanded_police_stations("not-a-station")["count"], 0)

if __name__ == "__main__":
    unittest.main()
