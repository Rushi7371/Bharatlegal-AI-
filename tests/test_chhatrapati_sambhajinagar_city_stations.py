import unittest
from app.chhatrapati_sambhajinagar_city_stations import search_chhatrapati_sambhajinagar_city_stations
class ChhatrapatiSambhajinagarCityStationsTests(unittest.TestCase):
 def test_city_station_and_cyber_counts(self):
  r=search_chhatrapati_sambhajinagar_city_stations()
  self.assertEqual(r["count"],18)
  self.assertEqual(r["general_police_stations"],17)
  self.assertEqual(r["cyber_police_stations"],1)
 def test_station_search_and_contact(self):
  r=search_chhatrapati_sambhajinagar_city_stations("City Chowk")
  self.assertEqual(r["count"],1)
  self.assertEqual(r["records"][0]["phone"],"0240-2240551")
  self.assertEqual(r["records"][0]["email"],"ps.citychowk.abad@mahapolice.gov.in")
 def test_cyber_station_separate(self):
  r=search_chhatrapati_sambhajinagar_city_stations("Cyber")
  self.assertEqual(r["records"][0]["record_type"],"cyber_police_station")
if __name__=="__main__": unittest.main()
