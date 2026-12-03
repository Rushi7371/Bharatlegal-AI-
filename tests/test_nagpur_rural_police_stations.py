import unittest

from app.nagpur_rural_police_stations import search_nagpur_rural_police_stations


class NagpurRuralPoliceDirectoryTests(unittest.TestCase):
    def test_chart_entries_and_homepage_count_discrepancy_are_preserved(self):
        result = search_nagpur_rural_police_stations()
        self.assertEqual(result["count"], 23)
        self.assertEqual(result["official_homepage_headline_station_count"], 21)
        self.assertEqual(result["organisational_chart_station_entry_count"], 23)

    def test_subdivision_search(self):
        result = search_nagpur_rural_police_stations("Savner")
        self.assertEqual(result["count"], 5)
        self.assertTrue(all(x["subdivision"] == "Savner" for x in result["records"]))

    def test_no_officer_mobile_numbers_are_included(self):
        result = search_nagpur_rural_police_stations()
        self.assertTrue(all("phone" not in x for x in result["records"]))

    def test_no_match(self):
        self.assertEqual(search_nagpur_rural_police_stations("not-a-station")["count"], 0)


if __name__ == "__main__":
    unittest.main()
