import unittest

from app.pune_city_smartcity_station_references import search_pune_city_smartcity_station_references


class PuneCitySmartCityStationReferenceTests(unittest.TestCase):
    def test_returns_three_source_status_categories(self):
        result = search_pune_city_smartcity_station_references()
        self.assertEqual(result["historical_reference_count"], 24)
        self.assertEqual(result["media_reported_inaugurated_count"], 7)
        self.assertEqual(result["government_approved_pending_demarcation_count"], 0)
        self.assertEqual(result["government_approved_jurisdiction_updated_count"], 5)
        self.assertEqual(result["total_reference_entries"], 36)
        self.assertEqual(result["count"], 36)
        self.assertFalse(result["is_complete_directory"])
        by_name = {x["name"]: x for x in result["stations"]}
        self.assertEqual(by_name["Swargate Police Station"]["record_type"], "historical_smart_city_facility_reference")
        self.assertEqual(by_name["Baner Police Station"]["record_type"], "media_reported_inaugurated_2024")
        self.assertEqual(by_name["Narhe Police Station"]["record_type"], "government_approved_jurisdiction_updated_2026")
        self.assertIn("thebridgechronicle.com", by_name["Narhe Police Station"]["source_url"])

    def test_search_filters_all_three_categories(self):
        for query, expected_type in [
            ("hadap", "historical_smart_city_facility_reference"),
            ("baner", "media_reported_inaugurated_2024"),
            ("narhe", "government_approved_jurisdiction_updated_2026"),
        ]:
            result = search_pune_city_smartcity_station_references(query)
            self.assertEqual(result["count"], 1)
            self.assertEqual(result["stations"][0]["record_type"], expected_type)

    def test_government_approved_stations_are_not_misrepresented_as_operational(self):
        result = search_pune_city_smartcity_station_references("lohegaon")
        self.assertEqual(result["stations"][0]["record_type"], "government_approved_jurisdiction_updated_2026")
        self.assertIn("Current opening/operational status is not independently confirmed", result["notice"])

    def test_search_does_not_mutate_source_data(self):
        search_pune_city_smartcity_station_references()
        self.assertEqual(search_pune_city_smartcity_station_references()["total_reference_entries"], 36)


if __name__ == "__main__":
    unittest.main()
