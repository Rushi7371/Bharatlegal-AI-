import unittest

from app.raigad_police_stations import (
    OFFICIAL_STATION_COUNT,
    STATIONS_BY_SUBDIVISION,
    search_raigad_police_stations,
)


class RaigadPoliceStationTests(unittest.TestCase):
    def test_official_subdivision_station_names_are_searchable(self):
        result = search_raigad_police_stations()
        self.assertEqual(result["district"], "Raigad")
        self.assertEqual(result["count"], 28)
        self.assertEqual(result["listed_station_count"], 28)
        self.assertEqual(result["official_reported_station_count"], OFFICIAL_STATION_COUNT)
        self.assertEqual(result["subdivisions"], 8)
        self.assertTrue(all(row["source_url"].startswith("https://www.raigadpolice.gov.in/") for row in result["records"]))

    def test_query_filters_by_station_or_subdivision(self):
        result = search_raigad_police_stations("Neral")
        self.assertEqual([row["name"] for row in result["records"]], ["Neral"])
        subdivision = search_raigad_police_stations("Karjat")
        self.assertEqual({row["subdivision"] for row in subdivision["records"]}, {"Karjat"})
        self.assertEqual(subdivision["count"], 3)

    def test_official_count_mismatch_is_disclosed(self):
        result = search_raigad_police_stations()
        self.assertIn("28 station names", result["notice"])
        self.assertIn("29 stations", result["notice"])


if __name__ == "__main__":
    unittest.main()
