import unittest

from app.parbhani_police_stations import search_parbhani_police_stations


class ParbhaniPoliceStationDirectoryTests(unittest.TestCase):
    def test_official_selector_station_count(self):
        result = search_parbhani_police_stations()
        self.assertEqual(result["count"], 19)
        self.assertEqual(result["published_station_count"], 19)

    def test_station_search(self):
        result = search_parbhani_police_stations("Nanalpeth")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["name"], "Nanalpeth")

    def test_station_phone_is_not_invented(self):
        result = search_parbhani_police_stations("Kotwali")
        self.assertNotIn("phone", result["records"][0])


if __name__ == "__main__":
    unittest.main()
