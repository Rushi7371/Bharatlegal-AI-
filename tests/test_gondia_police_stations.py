import unittest

from app.gondia_police_stations import search_gondia_police_stations


class GondiaPoliceDirectoryTests(unittest.TestCase):
    def test_official_count_and_subdivisions(self):
        result = search_gondia_police_stations()
        self.assertEqual(result["count"], 16)
        self.assertEqual(result["published_station_count"], 16)
        self.assertEqual({x["subdivision"] for x in result["records"]},
                         {"Gondia", "Amgaon", "Tiroda", "Deori"})

    def test_subdivision_search(self):
        result = search_gondia_police_stations("Deori")
        self.assertEqual(result["count"], 6)
        self.assertTrue(all(x["subdivision"] == "Deori" for x in result["records"]))

    def test_phone_numbers_are_not_invented(self):
        result = search_gondia_police_stations()
        self.assertTrue(all("phone" not in x for x in result["records"]))

    def test_no_match(self):
        self.assertEqual(search_gondia_police_stations("not-a-station")["count"], 0)


if __name__ == "__main__":
    unittest.main()
