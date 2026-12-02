import unittest

from app.pune_city_police_contacts import pune_city_police_contacts


class PuneCityPoliceContactsTests(unittest.TestCase):
    def test_returns_official_public_help_channels(self):
        result = pune_city_police_contacts()
        self.assertEqual(result["police_organisation"], "Pune City Police")
        self.assertEqual(result["count"], 14)
        self.assertFalse(result["station_level_directory_available"])
        numbers = {row["number"] for row in result["contacts"]}
        self.assertIn("112 / 100", numbers)
        self.assertIn("1091", numbers)
        self.assertIn("1090", numbers)
        self.assertIn("1098", numbers)
        self.assertIn("020-26208285", numbers)
        self.assertIn("020-26664000 / 020-26664800", numbers)

    def test_returns_fresh_contact_rows(self):
        first = pune_city_police_contacts()
        first["contacts"][0]["number"] = "changed"
        second = pune_city_police_contacts()
        self.assertEqual(second["contacts"][0]["number"], "112 / 100")


if __name__ == "__main__":
    unittest.main()
