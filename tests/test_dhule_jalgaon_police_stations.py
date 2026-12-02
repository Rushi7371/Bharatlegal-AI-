import unittest

from app.dhule_jalgaon_police_stations import search_dhule_jalgaon_police_stations


class DhuleJalgaonPoliceDirectoryTests(unittest.TestCase):
    def test_directory_counts_and_district_filters(self):
        all_rows = search_dhule_jalgaon_police_stations()
        self.assertEqual(all_rows["dhule_count"], 17)
        self.assertEqual(all_rows["jalgaon_count"], 36)
        self.assertEqual(all_rows["count"], 53)
        self.assertEqual(search_dhule_jalgaon_police_stations(district="Dhule")["count"], 17)
        self.assertEqual(search_dhule_jalgaon_police_stations(district="Jalgaon")["count"], 36)

    def test_station_search(self):
        result = search_dhule_jalgaon_police_stations("Dondaicha")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["phone"], "02566-244023")

    def test_jalgaon_email_is_published_data(self):
        result = search_dhule_jalgaon_police_stations("Chopda Rural")
        self.assertEqual(result["records"][0]["email"], "ps.chopdarural.jal@mahapolice.gov.in")

    def test_missing_dhule_number_is_not_invented(self):
        result = search_dhule_jalgaon_police_stations("Shirpur Taluka")
        self.assertEqual(result["records"][0]["phone"], "")


if __name__ == "__main__":
    unittest.main()
