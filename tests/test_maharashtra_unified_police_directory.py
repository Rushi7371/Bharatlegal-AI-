import unittest

from app.main import police_fir_maharashtra_directory


class MaharashtraUnifiedPoliceDirectoryTests(unittest.TestCase):
    def test_returns_unified_district_directory(self):
        result = police_fir_maharashtra_directory()
        self.assertEqual(result["jurisdiction"], "Maharashtra")
        self.assertEqual(result["datasets_searched"], 39)
        self.assertGreater(result["count"], 0)
        self.assertTrue(result["source_urls"])
        self.assertTrue(result["dataset_notices"])

    def test_gadchiroli_named_locations_are_searchable(self):
        result = police_fir_maharashtra_directory(district="Gadchiroli")
        self.assertEqual(result["count"], 5)
        self.assertEqual({row["name"] for row in result["records"]},
                         {"Nelgunda", "Kawande", "Tumarkothi", "Pengunda", "Fulnar Camp (Gunturwahi)"})

    def test_ratnagiri_sindhudurg_palghar_are_searchable(self):
        for district, expected in (("Ratnagiri", 18), ("Sindhudurg", 13), ("Palghar", 17), ("Mumbai Suburban", 57), ("Sangli", 26), ("Kolhapur", 27), ("Satara", 6), ("Chhatrapati Sambhajinagar City", 18), ("Mumbai City", 42), ("Chhatrapati Sambhajinagar Rural", 7)):
            result = police_fir_maharashtra_directory(district=district)
            self.assertEqual(result["count"], expected)

    def test_raigad_official_station_directory_is_searchable(self):
        result = police_fir_maharashtra_directory(district="Raigad")
        self.assertEqual(result["count"], 28)
        self.assertEqual({row["subdivision"] for row in result["records"]},
                         {"Alibag", "Roha", "Shriwardhan", "Mangaon", "Mahad", "Pen", "Khalapur", "Karjat"})
        self.assertTrue(any("28 station names" in item["notice"] for item in result["dataset_notices"] if item["dataset"] == "Raigad"))

    def test_solapur_rural_partial_snapshot_is_searchable(self):
        result = police_fir_maharashtra_directory(district="Solapur Rural")
        self.assertEqual(result["count"], 13)
        self.assertTrue(any(row.get("name") == "Karmala" for row in result["records"]))

    def test_station_query_filters_results(self):
        result = police_fir_maharashtra_directory(q="Buldhana City")
        self.assertGreater(result["count"], 0)
        self.assertTrue(any(item.get("name") == "Buldhana City" for item in result["records"]))

    def test_district_filter_is_applied(self):
        result = police_fir_maharashtra_directory(district="Washim")
        self.assertGreater(result["count"], 0)
        self.assertTrue(all("washim" in str(item.get("district", item.get("dataset", ""))).casefold()
                            for item in result["records"]))

    def test_query_length_is_limited(self):
        with self.assertRaises(Exception):
            police_fir_maharashtra_directory(q="x" * 101)


if __name__ == "__main__":
    unittest.main()
