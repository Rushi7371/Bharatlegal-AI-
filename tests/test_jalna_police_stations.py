import unittest

from app.jalna_police_stations import search_jalna_police_stations


class JalnaPoliceStationDirectoryTests(unittest.TestCase):
    def test_official_selector_count(self):
        result = search_jalna_police_stations()
        self.assertEqual(result["count"], 19)
        self.assertEqual(result["published_selector_entries"], 19)

    def test_station_search_and_published_contact(self):
        result = search_jalna_police_stations("Taluka Jalna")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["mobile"], "7798641505")
        self.assertEqual(result["records"][0]["phone"], "02482-225650")

    def test_contact_not_invented_when_missing(self):
        result = search_jalna_police_stations("Moujpuri")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["phone"], "")


if __name__ == "__main__":
    unittest.main()
