import unittest

from app.thane_police_stations import search_thane_police_stations


class ThanePoliceStationDirectoryTests(unittest.TestCase):
    def test_returns_limited_published_station_names(self):
        result = search_thane_police_stations()
        self.assertEqual(result["district"], "Thane")
        self.assertFalse(result["statewide_directory"])
        self.assertEqual(result["count"], 72)
        organisations = {row["police_organisation"] for row in result["stations"]}
        self.assertEqual(len(organisations), 4)

    def test_search_matches_station_name(self):
        result = search_thane_police_stations("vashi")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["stations"][0]["station"], "Vashi")
        self.assertEqual(result["stations"][0]["police_organisation"], "Navi Mumbai Police")

    def test_filter_by_organisation(self):
        result = search_thane_police_stations(organisation="Thane Rural")
        self.assertEqual(result["count"], 11)
        self.assertTrue(all(row["police_organisation"] == "Thane Rural Police" for row in result["stations"]))

    def test_unknown_station_returns_empty(self):
        result = search_thane_police_stations("no-such-station-xyz")
        self.assertEqual(result["count"], 0)
        self.assertEqual(result["stations"], [])


if __name__ == "__main__":
    unittest.main()
