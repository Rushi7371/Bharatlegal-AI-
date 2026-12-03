import unittest
from app.mumbai_suburban_police_stations import search_mumbai_suburban_police_stations
class MumbaiSuburbanTests(unittest.TestCase):
    def test_dated_district_directory(self):
        result=search_mumbai_suburban_police_stations()
        self.assertEqual(result["count"],57)
        self.assertEqual(result["source_last_updated"],"2022-01-18")
    def test_search_preserves_published_phone(self):
        result=search_mumbai_suburban_police_stations("Aarey")
        self.assertEqual(result["records"][0]["phone"],"022-29272485, 022-29272484")
if __name__=="__main__": unittest.main()
