import unittest

from app.wardha_police_stations import search_wardha_police_stations


class WardhaPoliceDirectoryTests(unittest.TestCase):
    def test_station_count_excludes_sdpo_offices(self):
        result = search_wardha_police_stations()
        self.assertEqual(result["count"], 19)
        self.assertEqual(result["published_station_entries"], 19)
        self.assertFalse(any("SDPO" in x["name"] for x in result["records"]))

    def test_station_search(self):
        result = search_wardha_police_stations("Wardha City")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["phone"], "8888813735")

    def test_all_station_records_have_published_contact(self):
        result = search_wardha_police_stations()
        self.assertTrue(all(x["phone"] for x in result["records"]))

    def test_no_match(self):
        self.assertEqual(search_wardha_police_stations("not-a-station")["count"], 0)


if __name__ == "__main__":
    unittest.main()
