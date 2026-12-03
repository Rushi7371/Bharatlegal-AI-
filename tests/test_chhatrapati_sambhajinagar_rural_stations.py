import unittest
from app.chhatrapati_sambhajinagar_rural_stations import search_chhatrapati_sambhajinagar_rural_stations
class ChhatrapatiSambhajinagarRuralStationsTests(unittest.TestCase):
 def test_official_seven_entries(self):
  r=search_chhatrapati_sambhajinagar_rural_stations()
  self.assertEqual(r["count"],7)
  self.assertEqual(r["official_listed_entry_count"],7)
 def test_taluka_search(self):
  r=search_chhatrapati_sambhajinagar_rural_stations("Gangapur")
  self.assertEqual(r["count"],1)
  self.assertEqual(r["records"][0]["phone"],"0240-2554111")
 def test_all_rows_have_primary_source(self):
  r=search_chhatrapati_sambhajinagar_rural_stations()
  self.assertTrue(all(x["source_url"]==r["source_urls"][0] for x in r["records"]))
if __name__=="__main__": unittest.main()
