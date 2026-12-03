import unittest

from app.gadchiroli_police_directory import search_gadchiroli_police_directory


class GadchiroliPoliceDirectoryTests(unittest.TestCase):
    def test_named_locations_are_returned_with_source_status(self):
        result = search_gadchiroli_police_directory()
        self.assertEqual(result["count"], 5)
        self.assertEqual(
            {row["name"] for row in result["records"]},
            {"Nelgunda", "Kawande", "Tumarkothi", "Pengunda", "Fulnar Camp (Gunturwahi)"},
        )
        tumarkothi = next(row for row in result["records"] if row["name"] == "Tumarkothi")
        self.assertEqual(tumarkothi["verification_status"],
                         "secondary_report_quoting_superintendent_of_police")

    def test_help_and_assistance_centres_are_not_misclassified_as_stations(self):
        pengunda = search_gadchiroli_police_directory("Pengunda")
        self.assertEqual(pengunda["records"][0]["record_type"], "police_help_centre")
        fulnar = search_gadchiroli_police_directory("Fulnar")
        self.assertEqual(fulnar["records"][0]["record_type"], "police_assistance_centre")

    def test_officially_announced_new_stations_are_classified_and_dated(self):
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

    def test_april_2025_government_snapshot_is_separate(self):
        result = search_gadchiroli_police_directory()
        snapshot = result["maharashtra_home_department_april_2025_snapshot"]
        self.assertEqual(snapshot["operational_ps_sps_aop_combined"], 66)
        self.assertEqual(len(snapshot["proposed_forward_operating_bases"]), 8)
        self.assertEqual(set(snapshot["commissioned_by_2025_04_03"]),
                         {"Pengunda", "Nelgunda", "Kawande"})

    def test_unlisted_station_contacts_are_not_invented(self):
        result = search_gadchiroli_police_directory()
        self.assertTrue(all(row["phone"] is None for row in result["records"]))
        self.assertEqual(result["official_contacts"]["emergency"], "112")

    def test_no_match(self):
        self.assertEqual(search_gadchiroli_police_directory("not-a-place")["count"], 0)


if __name__ == "__main__":
    unittest.main()
