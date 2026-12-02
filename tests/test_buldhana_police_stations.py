import unittest
from app.buldhana_police_stations import search_buldhana_police_stations
class BuldhanaPoliceDirectoryTests(unittest.TestCase):
 def test_station_count(self):
  r=search_buldhana_police_stations(); self.assertEqual(r["count"],33); self.assertEqual(r["range_reported_station_count"],33)
 def test_search(self):
  r=search_buldhana_police_stations("Amdapur"); self.assertEqual(r["records"][0]["phone"],"07264-264034"); self.assertEqual(r["records"][0]["email"],"ps.amdapur.buld@mahapolice.gov.in")
 def test_no_match(self): self.assertEqual(search_buldhana_police_stations("unknown")["count"],0)
if __name__ == "__main__": unittest.main()
