import unittest

from app.pune_rural_stations import search_pune_rural_stations


class PuneRuralStationDirectoryTests(unittest.TestCase):
    def test_returns_official_station_directory(self):
        result = search_pune_rural_stations()
        self.assertEqual(result["district"], "Pune")
        self.assertEqual(result["police_organisation"], "Pune Rural Police")
        self.assertEqual(result["count"], 34)
        self.assertFalse(result["statewide_directory"])
        self.assertTrue(all(row["phone"] for row in result["stations"]))

    def test_search_matches_station_name(self):
        result = search_pune_rural_stations("baramati")
        self.assertEqual(result["count"], 2)
        self.assertEqual(
            {row["station"] for row in result["stations"]},
            {"Baramati City", "Baramati Taluka"},
        )

    def test_unknown_search_returns_empty(self):
        result = search_pune_rural_stations("not-a-real-station")
        self.assertEqual(result["count"], 0)
        self.assertEqual(result["stations"], [])


if __name__ == "__main__":
    unittest.main()
