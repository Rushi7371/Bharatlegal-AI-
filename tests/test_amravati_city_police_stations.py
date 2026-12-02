import unittest
from app.amravati_city_police_stations import search_amravati_city_police_stations
class AmravatiCityDirectoryTests(unittest.TestCase):
    def test_published_station_entries(self):
        self.assertEqual(search_amravati_city_police_stations()["count"], 9)
    def test_search(self):
        result = search_amravati_city_police_stations("Rajapeth")
        self.assertEqual(result["records"][0]["phone"], "0721-2672010")
    def test_missing_number_blank(self):
        self.assertEqual(search_amravati_city_police_stations("Valgaon")["records"][0]["phone"], "")
if __name__ == "__main__":
    unittest.main()
