import unittest
from app.sangli_police_stations import search_sangli_police_stations
class SangliTests(unittest.TestCase):
    def test_station_count_and_cyber_classification(self):
        r=search_sangli_police_stations()
        self.assertEqual(r["count"],26)
        self.assertEqual(sum(x["record_type"]=="police_station" for x in r["records"]),25)
        self.assertEqual(sum(x["record_type"]=="cyber_police_station" for x in r["records"]),1)
    def test_subdivision_search(self):
        r=search_sangli_police_stations("Islampur")
        self.assertEqual({x["name"] for x in r["records"]},
                         {"Islampur","Shirala","Kokrud","Kurlap","Ashta","Kasegaon"})
    def test_source_notice(self):
        r=search_sangli_police_stations()
        self.assertIn("not inferred",r["notice"])
if __name__=="__main__": unittest.main()
