import unittest
from unittest.mock import patch

from fastapi import HTTPException
from app.main import police_fir_provider_lookup, police_fir_provider_catalog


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


    @patch("app.main._ecourtsindia_data_get")
    def test_catalogue_is_cached_for_one_hour(self, provider_get):
        from types import SimpleNamespace
        class State:
            pass
        request = SimpleNamespace(app=SimpleNamespace(state=State()))
        provider_get.return_value = {"data": {"states": [{"stateCode": "MH"}]}}
        first = police_fir_provider_catalog(request)
        second = police_fir_provider_catalog(request)
        self.assertEqual(first["cache"], "miss")
        self.assertEqual(second["cache"], "hit")
        self.assertEqual(provider_get.call_count, 1)

    @patch("app.main._ecourtsindia_data_get")
    def test_catalogue_rejects_unexpected_provider_shape(self, provider_get):
        from types import SimpleNamespace
        class State:
            pass
        request = SimpleNamespace(app=SimpleNamespace(state=State()))
        provider_get.return_value = {"unexpected": []}
        with self.assertRaises(HTTPException):
            police_fir_provider_catalog(request)

    def test_requires_exactly_one_station_identifier(self):
        with self.assertRaises(HTTPException):
            police_fir_provider_lookup(fir_number="45", year=2024)

    def test_station_name_requires_district(self):
        with self.assertRaises(HTTPException):
            police_fir_provider_lookup(fir_number="45", year=2024, station="Shivajinagar")


    @patch("app.main._ecourtsindia_data_get")
    def test_embedded_four_digit_year_can_be_used_without_separate_year(self, provider_get):
        provider_get.return_value = {"data": {"status": "AVAILABLE"}}
        police_fir_provider_lookup(fir_number="0045/2026", station_code="19372021")
        self.assertEqual(provider_get.call_args.args[1]["year"], None)

    def test_year_is_required_when_number_does_not_include_it(self):
        with self.assertRaises(HTTPException):
            police_fir_provider_lookup(fir_number="45", station_code="19372021")

    @patch("app.main._ecourtsindia_data_get")
    def test_rejects_provider_payload_without_availability_status(self, provider_get):
        provider_get.return_value = {"data": {"fir": {}}}
        with self.assertRaises(HTTPException) as context:
            police_fir_provider_lookup(fir_number="0045/2026", station_code="19372021")
        self.assertEqual(context.exception.status_code, 502)

    def test_rejects_invalid_fir_number_and_year(self):
        with self.assertRaises(HTTPException):
            police_fir_provider_lookup(fir_number="*", year=2024, station_code="19372021")
        with self.assertRaises(HTTPException):
            police_fir_provider_lookup(fir_number="45", year=1800, station_code="19372021")


if __name__ == "__main__":
    unittest.main()
