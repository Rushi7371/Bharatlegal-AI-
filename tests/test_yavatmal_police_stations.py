import unittest
from app.yavatmal_police_stations import search_yavatmal_police_stations
class YavatmalPoliceDirectoryTests(unittest.TestCase):
    def test_station_count(self):
        result = search_yavatmal_police_stations()
        self.assertEqual(result["count"], 31)
        self.assertEqual(result["range_reported_station_count"], 31)
    def test_subdivision_filter(self):
        result = search_yavatmal_police_stations("Wani")
        self.assertEqual({x["name"] for x in result["records"]}, {"Wani", "Maregaon", "Shirpur", "Mukutban", "Patan"})
    def test_no_match(self):
        self.assertEqual(search_yavatmal_police_stations("not-a-station")["count"], 0)
if __name__ == "__main__":
    unittest.main()
