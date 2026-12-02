import unittest

from app.beed_police_stations import search_beed_police_stations


class BeedPoliceStationDirectoryTests(unittest.TestCase):
    def test_all_twenty_nine_published_entries(self):
        result = search_beed_police_stations()
        self.assertEqual(result["count"], 29)
        self.assertEqual(result["published_entries"], 29)
        self.assertEqual(result["beed_police_locator_count"], 28)
        self.assertIn("reports 28 stations", result["notice"])

    def test_search_by_station_and_phone(self):
        result = search_beed_police_stations("Ambajogai City")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["phone"], "02446-247100")

    def test_search_email(self):
        result = search_beed_police_stations("ps.cyber.beed")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["name"], "Cyber Police Station")

    def test_second_page_entry(self):
        result = search_beed_police_stations("Yusuf Wadgaon")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["phone"], "02445-232504")
        self.assertTrue(result["records"][0]["source_url"].endswith("/page/2/"))


if __name__ == "__main__":
    unittest.main()
