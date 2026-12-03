import unittest
from app.mumbai_city_police_stations import search_mumbai_city_police_stations
class MumbaiCityPoliceStationsTests(unittest.TestCase):
 def test_partial_source_snapshot_counts(self):
  r=search_mumbai_city_police_stations()
  self.assertEqual(r["count"],42)
  self.assertEqual(r["general_police_stations"],37)
  self.assertEqual(r["cyber_police_units"],5)
  self.assertEqual(r["official_organisational_structure_station_count"],93)
 def test_station_contact_search(self):
  r=search_mumbai_city_police_stations("BKC")
  self.assertEqual(r["count"],1)
  self.assertEqual(r["records"][0]["phone"],"26504481, 26504482")
  self.assertEqual(r["records"][0]["email"],"ps.bkc.mum@mahapolice.gov.in")
 def test_cyber_unit_not_counted_as_general_station(self):
  r=search_mumbai_city_police_stations("South Regional Cyber")
  self.assertEqual(r["records"][0]["record_type"],"cyber_police_unit")
if __name__=="__main__": unittest.main()
