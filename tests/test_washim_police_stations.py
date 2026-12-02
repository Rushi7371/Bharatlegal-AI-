import unittest
from app.washim_police_stations import search_washim_police_stations

class WashimPoliceDirectoryTests(unittest.TestCase):
    def test_published_contacts(self):
        result = search_washim_police_stations()
        self.assertEqual(result["count"], 10)
        self.assertEqual(result["range_reported_station_count"], 13)
    def test_search(self):
        result = search_washim_police_stations("Karanja")
        self.assertEqual(result["records"][0]["phone"], "07256-222088")

if __name__ == "__main__":
    unittest.main()
