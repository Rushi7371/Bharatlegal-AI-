import unittest

from app.main import police_fir_maharashtra_directory


class MaharashtraCityUnifiedSearchTests(unittest.TestCase):
    def test_pune_city_references_are_in_unified_search(self):
        result = police_fir_maharashtra_directory(q="Baner", district="Pune")
        self.assertGreaterEqual(result["datasets_searched"], 39)
        self.assertTrue(any(
            row["name"] == "Baner Police Station"
            and row["dataset"] == "Pune City"
            and row["record_type"] == "media_reported_inaugurated_2024"
            for row in result["records"]
        ))
        self.assertTrue(any("indianexpress.com" in url for url in result["source_urls"]))

    def test_solapur_city_references_are_in_unified_search(self):
        result = police_fir_maharashtra_directory(q="Fojdar", district="Solapur")
        self.assertTrue(any(
            row["name"] == "Fojdar Chawdi"
            and row["dataset"] == "Solapur City"
            and row["record_type"] == "municipal_public_contact_listing"
            for row in result["records"]
        ))
        self.assertTrue(any("solapurcorporation.gov.in" in url for url in result["source_urls"]))

    def test_city_reference_records_remain_source_qualified(self):
        pune = police_fir_maharashtra_directory(q="Narhe", district="Pune")
        self.assertTrue(any(
            row["record_type"] == "government_approved_jurisdiction_updated_2026"
            for row in pune["records"]
        ))
        solapur = police_fir_maharashtra_directory(q="Jodbhavi", district="Solapur")
        self.assertTrue(any(
            row["record_type"] == "nic_hosted_irad_station_reference"
            for row in solapur["records"]
        ))


if __name__ == "__main__":
    unittest.main()
