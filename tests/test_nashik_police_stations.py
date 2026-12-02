import unittest

from app.nashik_police_stations import search_nashik_police_stations


class NashikPoliceStationDirectoryTests(unittest.TestCase):
    def test_returns_city_and_rural_records_with_distinct_organisations(self):
        result = search_nashik_police_stations()
        self.assertEqual(result["urban_count"], 13)
        self.assertEqual(result["rural_count"], 40)
        self.assertEqual(result["count"], 53)
        organisations = {row["organisation"] for row in result["records"]}
        self.assertEqual(organisations, {"Nashik City", "Nashik Rural"})

    def test_filters_by_station_name(self):
        result = search_nashik_police_stations("Igatpuri")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["name"], "Igatpuri Police Station")

    def test_filters_city_and_rural_independently(self):
        city = search_nashik_police_stations(organisation="City")
        rural = search_nashik_police_stations(organisation="Rural")
        self.assertEqual(city["count"], 13)
        self.assertEqual(rural["count"], 40)

    def test_rural_record_has_published_phone(self):
        result = search_nashik_police_stations("Malegaon City")
        self.assertTrue(result["records"][0]["phone"])


if __name__ == "__main__":
    unittest.main()
