import unittest

from app.maharashtra_police_coverage import maharashtra_police_coverage


class MaharashtraPoliceCoverageTests(unittest.TestCase):
    def test_all_36_revenue_districts_are_explicitly_accounted_for(self):
        result = maharashtra_police_coverage()
        self.assertEqual(result["revenue_district_count"], 36)
        self.assertEqual(result["districts_represented"], 36)
        self.assertEqual(len(result["districts"]), 36)
        self.assertEqual(len({row["district"] for row in result["districts"]}), 36)

    def test_no_district_is_misrepresented_as_complete_or_live(self):
        result = maharashtra_police_coverage()
        self.assertEqual(result["complete_station_directories"], 0)
        self.assertFalse(result["live_fir_connected"])
        self.assertTrue(all(row["station_directory_complete"] is False for row in result["districts"]))
        self.assertTrue(all(row["live_fir_connected"] is False for row in result["districts"]))

    def test_known_city_and_historical_gaps_are_disclosed(self):
        result = maharashtra_police_coverage()
        by_district = {row["district"]: row for row in result["districts"]}
        self.assertIn("Pune City", by_district["Pune"]["coverage_note"])
        self.assertIn("Solapur City", by_district["Solapur"]["coverage_note"])
        self.assertEqual(by_district["Hingoli"]["coverage_status"], "third_party_index_only")
        self.assertEqual(by_district["Mumbai Suburban"]["coverage_status"], "historical_snapshot")
        self.assertIn("Pune City and Solapur City", result["notice"])


if __name__ == "__main__":
    unittest.main()
