import unittest
from app.amravati_rural_police_stations import search_amravati_rural_police_stations
class AmravatiRuralDirectoryTests(unittest.TestCase):
    def test_station_count(self):
        result = search_amravati_rural_police_stations()
        self.assertEqual(result["count"], 31)
        self.assertEqual(result["range_reported_station_count"], 31)
    def test_search(self):
        result = search_amravati_rural_police_stations("Achalpur")
        self.assertEqual(result["records"][0]["phone"], "0723250036")
    def test_missing_phone_blank(self):
        result = search_amravati_rural_police_stations("Sarmaspura")
        self.assertEqual(result["records"][0]["phone"], "")
if __name__ == "__main__":
    unittest.main()
