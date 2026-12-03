import unittest

from app.solapur_city_station_references import search_solapur_city_station_references


class SolapurCityStationReferenceTests(unittest.TestCase):
    def test_returns_both_source_specific_sets(self):
        result = search_solapur_city_station_references()
        self.assertEqual(result["municipal_contact_count"], 5)
        self.assertEqual(result["nic_irad_reference_count"], 7)
        self.assertEqual(result["count"], 12)
        self.assertFalse(result["station_roster_complete"])
        self.assertFalse(result["live_fir_connected"])

    def test_search_filters_both_sources(self):
        result = search_solapur_city_station_references("jail")
        self.assertEqual(result["count"], 2)
        self.assertTrue(all("Jail" in row["name"] for row in result["stations"]))

    def test_source_provenance_is_retained(self):
        result = search_solapur_city_station_references("jodbhavi")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["stations"][0]["record_type"], "nic_hosted_irad_station_reference")
        self.assertIn("solapurcorporation.gov.in", result["sources"][0]["url"])


if __name__ == "__main__":
    unittest.main()
