import unittest
from app.akola_police_stations import search_akola_police_stations

class AkolaPoliceDirectoryTests(unittest.TestCase):
    def test_station_count_matches_range_report(self):
        result = search_akola_police_stations()
        self.assertEqual(result["count"], 23)
        self.assertEqual(result["published_station_count"], 23)
        self.assertEqual(result["range_reported_station_count"], 23)
    def test_station_contact_search(self):
        result = search_akola_police_stations("City Kotwali")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["phone"], "07242445320")
        self.assertEqual(result["records"][0]["mobile"], "9552534796")
    def test_missing_mobile_remains_blank(self):
        result = search_akola_police_stations("Dabki Road")
        self.assertEqual(result["records"][0]["mobile"], "")

if __name__ == "__main__":
    unittest.main()
