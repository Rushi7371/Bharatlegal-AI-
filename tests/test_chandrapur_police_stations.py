import unittest

from app.chandrapur_police_stations import search_chandrapur_police_stations


class ChandrapurPoliceDirectoryTests(unittest.TestCase):
    def test_official_station_count_and_subdivisions(self):
        result = search_chandrapur_police_stations()
        self.assertEqual(result["count"], 32)
        self.assertEqual(result["published_station_entries"], 32)
        self.assertEqual(result["subdivision_count"], 6)
        self.assertEqual({x["subdivision"] for x in result["records"]},
                         {"Chandrapur", "Warora", "Mul", "Bramhapuri", "Rajura", "Gadchandur"})

    def test_station_search(self):
        result = search_chandrapur_police_stations("Ghuggus")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["name"], "Ghuggus")

    def test_only_matched_public_numbers_are_returned(self):
        result = search_chandrapur_police_stations()
        self.assertTrue(any(x["phone"] == "07172-252200" for x in result["records"]))
        self.assertTrue(any(x["phone"] is None for x in result["records"]))

    def test_no_match(self):
        self.assertEqual(search_chandrapur_police_stations("not-a-station")["count"], 0)


if __name__ == "__main__":
    unittest.main()
