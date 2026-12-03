import unittest
from unittest.mock import patch

from fastapi import HTTPException
from app.main import police_fir_provider_lookup


class PoliceFirProviderLookupTests(unittest.TestCase):
    @patch("app.main._ecourtsindia_data_get")
    def test_lookup_uses_provider_station_and_district(self, provider_get):
        provider_get.return_value = {"data": {"status": "AVAILABLE"}}
        result = police_fir_provider_lookup(
            state="mh", fir_number="0045/2026", year=2026,
            station="Shivajinagar", district="Pune City"
        )
        provider_get.assert_called_once_with(
            "/api/partner/fir/lookup",
            {"state": "MH", "firNumber": "0045/2026", "year": 2026,
             "station": "Shivajinagar", "stationCode": None, "district": "Pune City"}
        )
        self.assertEqual(result["lookup_cost"], "free")
        self.assertIn("not a finding of guilt", result["notice"])

    @patch("app.main._ecourtsindia_data_get")
    def test_lookup_accepts_station_code(self, provider_get):
        provider_get.return_value = {"data": {"status": "NOT_FOUND"}}
        result = police_fir_provider_lookup(
            fir_number="45", year=2024, station_code="19372021"
        )
        self.assertEqual(result["result"]["data"]["status"], "NOT_FOUND")

    def test_requires_exactly_one_station_identifier(self):
        with self.assertRaises(HTTPException):
            police_fir_provider_lookup(fir_number="45", year=2024)

    def test_station_name_requires_district(self):
        with self.assertRaises(HTTPException):
            police_fir_provider_lookup(fir_number="45", year=2024, station="Shivajinagar")

    def test_rejects_invalid_fir_number_and_year(self):
        with self.assertRaises(HTTPException):
            police_fir_provider_lookup(fir_number="*", year=2024, station_code="19372021")
        with self.assertRaises(HTTPException):
            police_fir_provider_lookup(fir_number="45", year=1800, station_code="19372021")


if __name__ == "__main__":
    unittest.main()
