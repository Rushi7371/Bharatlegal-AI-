import unittest

from app.bhandara_police_stations import search_bhandara_police_stations


class BhandaraPoliceDirectoryTests(unittest.TestCase):
    def test_official_station_entries_and_specialist_split(self):
        result = search_bhandara_police_stations()
        self.assertEqual(result["count"], 18)
        self.assertEqual(result["published_station_entries"], 18)
        self.assertEqual(result["general_police_stations"], 17)
        self.assertEqual(result["specialist_station_entries"], 1)

    def test_station_contact_search(self):
        result = search_bhandara_police_stations("Bhandara")
        self.assertTrue(any(x["name"] == "Bhandara" and x["phone"] == "9823791692"
                            for x in result["records"]))

    def test_cyber_station_is_separately_labelled(self):
        result = search_bhandara_police_stations("Cyber")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["record_type"], "specialist_cyber_police_station")

    def test_no_match(self):
        self.assertEqual(search_bhandara_police_stations("not-a-station")["count"], 0)


if __name__ == "__main__":
    unittest.main()
