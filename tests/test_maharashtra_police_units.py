import unittest

from app.maharashtra_police_units import list_maharashtra_police_units


class MaharashtraPoliceUnitDirectoryTests(unittest.TestCase):
    def test_directory_returns_published_unit_entries(self):
        result = list_maharashtra_police_units()
        self.assertEqual(result["jurisdiction"], "Maharashtra")
        self.assertEqual(result["directory_type"], "police_unit_websites")
        self.assertFalse(result["station_level_coverage"])
        self.assertFalse(result["live_fir_data_connected"])
        context = result["organisational_context"]
        self.assertEqual(context["reported_total_units"], 104)
        self.assertEqual(context["reported_police_districts"], 36)
        self.assertEqual(context["reported_railway_police_districts"], 4)
        self.assertEqual(context["reported_police_stations"], 1165)
        self.assertGreaterEqual(result["count"], 40)
        self.assertTrue(all(row["unit"] and row["published_websites"] for row in result["units"]))

    def test_search_matches_unit_name_case_insensitively(self):
        result = list_maharashtra_police_units("pUnE")
        names = [row["unit"] for row in result["units"]]
        self.assertIn("Pune City", names)
        self.assertIn("Pune Rural", names)
        self.assertGreaterEqual(result["count"], 2)

    def test_search_matches_published_website_reference(self):
        result = list_maharashtra_police_units("beedpolice")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["units"][0]["unit"], "Beed")

    def test_unknown_search_returns_empty_result(self):
        result = list_maharashtra_police_units("no-such-police-unit-xyz")
        self.assertEqual(result["count"], 0)
        self.assertEqual(result["units"], [])


if __name__ == "__main__":
    unittest.main()
