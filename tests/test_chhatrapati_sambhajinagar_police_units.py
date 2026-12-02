import unittest
from app.chhatrapati_sambhajinagar_police_units import get_chhatrapati_sambhajinagar_police_units
class ChhatrapatiSambhajinagarPoliceUnitsTests(unittest.TestCase):
 def test_city_and_rural_are_separate(self):
  r=get_chhatrapati_sambhajinagar_police_units()
  self.assertEqual(r["city"]["unit"],"Chhatrapati Sambhajinagar City")
  self.assertEqual(r["rural"]["unit"],"Chhatrapati Sambhajinagar Rural")
 def test_city_official_helplines(self):
  c=get_chhatrapati_sambhajinagar_police_units()["city"]
  self.assertEqual(c["control_room"],"0240-2240500")
  self.assertEqual(c["cybercrime_helpline"],"1930")
 def test_rural_contact_and_uncertainty(self):
  r=get_chhatrapati_sambhajinagar_police_units()["rural"]
  self.assertEqual(r["sp_office_email"],"sp.aurangabad.r@mahapolice.gov.in")
  self.assertEqual(r["station_entries_currently_listed_on_range_site"],22)
  self.assertFalse(r["station_names_extracted"])
if __name__=="__main__": unittest.main()
