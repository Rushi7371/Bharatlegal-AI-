import unittest
from app.satara_police_stations import search_satara_police_stations
from app.solapur_rural_cctns_status import get_solapur_rural_cctns_status
from app.solapur_rural_police_stations import search_solapur_rural_police_stations
class SataraAndSolapurTests(unittest.TestCase):
 def test_satara_partial_contacts(self):
  r=search_satara_police_stations()
  self.assertEqual(r["count"],6)
  self.assertEqual(r["official_district_station_count"],32)
 def test_satara_search(self):
  r=search_satara_police_stations("Koregaon")
  self.assertEqual(r["records"][0]["phone"],"02163220233")
 def test_solapur_rural_station_snapshot_and_search(self):
  r=search_solapur_rural_police_stations()
  self.assertEqual(r["count"],13)
  self.assertEqual(r["official_district_station_count"],25)
  self.assertEqual(search_solapur_rural_police_stations("Karmala")["records"][0]["name"],"Karmala")
 def test_solapur_cctns_does_not_claim_public_api(self):
  r=get_solapur_rural_cctns_status()
  self.assertTrue(r["cctns_implementation_reported"])
  self.assertFalse(r["public_api_access_confirmed"])
  self.assertFalse(r["bharatlegal_live_fir_connection"])
if __name__=="__main__": unittest.main()
