import unittest
from app.ratnagiri_police_stations import search_ratnagiri_police_stations
class RatnagiriTests(unittest.TestCase):
    def test_official_two_page_directory(self):
        r=search_ratnagiri_police_stations()
        self.assertEqual(r["count"],18)
        self.assertEqual(len(r["source_urls"]),2)
    def test_search(self):
        r=search_ratnagiri_police_stations("Ratnagiri City")
        self.assertEqual(r["records"][0]["phone"],"02352-222333")
if __name__=="__main__": unittest.main()
