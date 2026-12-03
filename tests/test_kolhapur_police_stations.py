import unittest
from app.kolhapur_police_stations import search_kolhapur_police_stations
class KolhapurPoliceStationsTests(unittest.TestCase):
    def test_named_records_are_source_qualified(self):
        r=search_kolhapur_police_stations()
        self.assertEqual(r["count"],27)
        self.assertEqual(r["official_district_station_count"],31)
        self.assertTrue(all(x["source_url"] for x in r["records"]))
    def test_search_and_contact_fields(self):
        r=search_kolhapur_police_stations("Ajara")
        self.assertEqual(r["count"],1)
        self.assertEqual(r["records"][0]["phone"],"9684005941")
        self.assertEqual(r["records"][0]["email"],"ajaraps.kop@mahapolice.gov.in")
    def test_unverified_contacts_are_null(self):
        r=search_kolhapur_police_stations("Jaysingpur")
        self.assertIsNone(r["records"][0]["phone"])
if __name__=="__main__": unittest.main()
