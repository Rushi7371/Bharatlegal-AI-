import unittest
from app.sindhudurg_police_stations import search_sindhudurg_police_stations
class SindhudurgTests(unittest.TestCase):
    def test_official_directory(self):
        self.assertEqual(search_sindhudurg_police_stations()["count"],13)
    def test_search(self):
        r=search_sindhudurg_police_stations("Sawantwadi")
        station = next(row for row in r["records"] if row["name"] == "Sawantwadi")
        self.assertEqual(station["phone"],"02363272064")
if __name__=="__main__": unittest.main()
