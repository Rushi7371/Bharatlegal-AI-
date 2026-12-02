import unittest

from app.pune_city_smartcity_station_references import search_pune_city_smartcity_station_references


class PuneCitySmartCityStationReferenceTests(unittest.TestCase):
    def test_returns_historical_non_exhaustive_facility_references(self):
        result = search_pune_city_smartcity_station_references()
        self.assertEqual(result["total_reference_entries"], 24)
        self.assertEqual(result["count"], 24)
        self.assertFalse(result["is_complete_directory"])
        self.assertIn("Swargate Police Station", [x["name"] for x in result["stations"]])

    def test_search_filters_case_insensitively(self):
        result = search_pune_city_smartcity_station_references("hadap")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["stations"][0]["name"], "Hadapsar Police Station")

    def test_search_does_not_mutate_source_data(self):
        search_pune_city_smartcity_station_references()
        result = search_pune_city_smartcity_station_references()
        self.assertEqual(result["total_reference_entries"], 24)


if __name__ == "__main__":
    unittest.main()
