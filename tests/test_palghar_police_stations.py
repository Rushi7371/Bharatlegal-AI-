import unittest
from app.palghar_police_stations import search_palghar_police_stations
class PalgharTests(unittest.TestCase):
    def test_station_and_cyber_classification(self):
        r=search_palghar_police_stations()
        self.assertEqual(r["count"],17)
        self.assertEqual(sum(x["record_type"]=="cyber_police_station" for x in r["records"]),1)
    def test_search(self):
        r=search_palghar_police_stations("Boisar")
        self.assertEqual(r["records"][0]["phone"],"8669604044")
if __name__=="__main__": unittest.main()
