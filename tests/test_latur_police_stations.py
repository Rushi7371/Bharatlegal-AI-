import unittest

from app.latur_police_stations import search_latur_police_stations


class LaturPoliceStationDirectoryTests(unittest.TestCase):
    def test_org_structure_station_count(self):
        result = search_latur_police_stations()
        self.assertEqual(result["count"], 24)
        self.assertEqual(result["published_station_count"], 24)

    def test_search_station_and_published_phone(self):
        result = search_latur_police_stations("Gandhi Chowk")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["phone"], "02382242100")

    def test_station_without_published_phone_stays_blank(self):
        result = search_latur_police_stations("Vadhavna")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["phone"], "")
        self.assertEqual(result["records"][0]["contact_status"], "phone_not_listed_in_district_directory")

    def test_sdpo_not_counted_as_police_station(self):
        result = search_latur_police_stations("SDPO Nilanga")
        self.assertEqual(result["count"], 0)
        self.assertIn("SDPO Nilanga", result["notice"])


if __name__ == "__main__":
    unittest.main()
