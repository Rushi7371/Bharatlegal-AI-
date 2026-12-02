import unittest

from app.nagpur_city_police_stations import search_nagpur_city_police_stations


class NagpurCityPoliceDirectoryTests(unittest.TestCase):
    def test_station_entries_and_specialist_split(self):
        result = search_nagpur_city_police_stations()
        self.assertEqual(result["count"], 37)
        self.assertEqual(result["published_station_entries"], 37)
        self.assertEqual(result["general_police_stations"], 35)
        self.assertEqual(result["specialist_station_entries"], 2)

    def test_public_contact_search(self):
        result = search_nagpur_city_police_stations("Ambazari")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["phone"], "0712-2560008")

    def test_cyber_stations_are_separately_labelled(self):
        result = search_nagpur_city_police_stations("Cyber")
        self.assertEqual(result["count"], 2)
        self.assertTrue(all(x["record_type"] == "specialist_cyber_police_station"
                            for x in result["records"]))

    def test_no_match(self):
        self.assertEqual(search_nagpur_city_police_stations("not-a-station")["count"], 0)


if __name__ == "__main__":
    unittest.main()
