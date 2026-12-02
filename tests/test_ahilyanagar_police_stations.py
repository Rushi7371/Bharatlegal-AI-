import unittest

from app.ahilyanagar_police_stations import search_ahilyanagar_police_stations


class AhilyanagarPoliceStationDirectoryTests(unittest.TestCase):
    def test_returns_ten_published_entries(self):
        result = search_ahilyanagar_police_stations()
        self.assertEqual(result["count"], 29)
        self.assertEqual(result["published_entries"], 29)
        self.assertEqual(result["district"], "Ahilyanagar")

    def test_searches_station_and_contact_fields(self):
        result = search_ahilyanagar_police_stations("Kopargaon")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["phone"], "02423-222333")
        self.assertEqual(result["records"][0]["pincode"], "423601")

    def test_search_case_insensitive(self):
        self.assertEqual(search_ahilyanagar_police_stations("kotwali")["count"], 1)


if __name__ == "__main__":
    unittest.main()
