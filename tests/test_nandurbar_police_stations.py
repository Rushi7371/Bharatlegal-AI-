import unittest

from app.nandurbar_police_stations import search_nandurbar_police_stations


class NandurbarPoliceDirectoryTests(unittest.TestCase):
    def test_official_station_count_and_subdivisions(self):
        result = search_nandurbar_police_stations()
        self.assertEqual(result["count"], 12)
        self.assertEqual(result["published_station_count"], 12)
        self.assertEqual({x["subdivision"] for x in result["records"]}, {"Nandurbar", "Shahada", "Akkalkuva"})

    def test_station_contacts_are_official_landlines_and_emails(self):
        result = search_nandurbar_police_stations("Nandurbar City")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["phone"], "02564222200")
        self.assertEqual(result["records"][0]["email"], "pi.nandurbarcity@mahapolice.gov.in")

    def test_mobile_numbers_are_not_included(self):
        result = search_nandurbar_police_stations()
        self.assertTrue(all(len(x["phone"]) <= 11 for x in result["records"]))
        self.assertTrue(all("90289545" not in x["phone"] for x in result["records"]))

    def test_no_match(self):
        self.assertEqual(search_nandurbar_police_stations("not-a-station")["count"], 0)


if __name__ == "__main__":
    unittest.main()
