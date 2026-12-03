import unittest

from app.pune_city_smartcity_station_references import search_pune_city_smartcity_station_references


class PuneCitySmartCityStationReferenceTests(unittest.TestCase):
    def test_returns_historical_and_media_reported_inauguration_references(self):
        result = search_pune_city_smartcity_station_references()
        self.assertEqual(result["historical_reference_count"], 24)
        self.assertEqual(result["media_reported_inaugurated_count"], 7)
        self.assertEqual(result["total_reference_entries"], 31)
        self.assertEqual(result["count"], 31)
        self.assertFalse(result["is_complete_directory"])
        by_name = {x["name"]: x for x in result["stations"]}
        self.assertEqual(by_name["Swargate Police Station"]["record_type"], "historical_smart_city_facility_reference")
        self.assertEqual(by_name["Baner Police Station"]["record_type"], "media_reported_inaugurated_2024")
        self.assertIn("indianexpress.com", by_name["Baner Police Station"]["source_url"])

    def test_search_filters_case_insensitively_across_both_sources(self):
        result = search_pune_city_smartcity_station_references("hadap")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["stations"][0]["name"], "Hadapsar Police Station")
        newer = search_pune_city_smartcity_station_references("baner")
        self.assertEqual(newer["count"], 1)
        self.assertEqual(newer["stations"][0]["record_type"], "media_reported_inaugurated_2024")

    def test_search_does_not_mutate_source_data(self):
        search_pune_city_smartcity_station_references()
        result = search_pune_city_smartcity_station_references()
        self.assertEqual(result["total_reference_entries"], 31)


if __name__ == "__main__":
    unittest.main()
