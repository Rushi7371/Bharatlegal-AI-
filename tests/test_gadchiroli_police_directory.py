import unittest

from app.gadchiroli_police_directory import search_gadchiroli_police_directory


class GadchiroliPoliceDirectoryTests(unittest.TestCase):
    def test_only_officially_named_locations_are_returned(self):
        result = search_gadchiroli_police_directory()
        self.assertEqual(result["count"], 3)
        self.assertEqual(
            {row["name"] for row in result["records"]},
            {"Nelgunda", "Kawande", "Pengunda"},
        )

    def test_police_help_centre_is_not_misclassified_as_station(self):
        result = search_gadchiroli_police_directory("Pengunda")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["record_type"], "police_help_centre")

    def test_new_stations_are_classified_and_dated(self):
        result = search_gadchiroli_police_directory("Bhamragad")
        stations = [row for row in result["records"] if row["record_type"] == "police_station"]
        self.assertEqual({row["name"] for row in stations}, {"Nelgunda", "Kawande"})
        self.assertTrue(all(row["established_date"] for row in stations))

    def test_older_administrative_counts_are_separate_and_labelled(self):
        result = search_gadchiroli_police_directory()
        counts = result["legacy_administrative_counts"]
        self.assertEqual(counts["police_stations"], 14)
        self.assertEqual(counts["sub_police_stations"], 14)
        self.assertEqual(counts["armed_out_posts"], 14)
        self.assertIn("older_", counts["status"])

    def test_unlisted_station_contacts_are_not_invented(self):
        result = search_gadchiroli_police_directory()
        self.assertTrue(all(row["phone"] is None for row in result["records"]))
        self.assertEqual(result["official_contacts"]["emergency"], "112")

    def test_no_match(self):
        self.assertEqual(search_gadchiroli_police_directory("not-a-place")["count"], 0)


if __name__ == "__main__":
    unittest.main()
