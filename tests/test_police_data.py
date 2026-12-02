import unittest

from app.police_data import public_police_catalogue


class PublicPoliceCatalogueTests(unittest.TestCase):
    def test_only_official_https_portals_are_listed(self):
        data = public_police_catalogue()
        self.assertEqual(data["mode"], "official_portal_directory")
        self.assertFalse(data["live_records_connected"])
        self.assertFalse(data["private_cctns_access"])
        self.assertFalse(data["personal_data_ingestion"])
        self.assertTrue(data["services"])
        for service in data["services"]:
            self.assertTrue(service["url"].startswith("https://"))

    def test_fir_portal_constraints_are_explicit(self):
        data = public_police_catalogue()
        fir = next(item for item in data["services"] if item["id"] == "maharashtra-published-firs")
        self.assertEqual(fir["search_constraints"]["maximum_date_interval_days"], 90)
        self.assertEqual(fir["search_constraints"]["start_date_after"], "2017-01-01")
        self.assertEqual(fir["integration_status"], "portal_link_only")


if __name__ == "__main__":
    unittest.main()
