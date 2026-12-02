import unittest

from app.dharashiv_police_stations import search_dharashiv_police_stations


class DharashivPoliceStationDirectoryTests(unittest.TestCase):
    def test_official_org_structure_count(self):
        result = search_dharashiv_police_stations()
        self.assertEqual(result["count"], 18)
        self.assertEqual(result["published_station_count"], 18)

    def test_station_search_and_phone(self):
        result = search_dharashiv_police_stations("Anandnagar")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["records"][0]["phone"], "02472223203")

    def test_thane_rural_staff_not_imported(self):
        result = search_dharashiv_police_stations("Ganeshpuri")
        self.assertEqual(result["count"], 0)


if __name__ == "__main__":
    unittest.main()
