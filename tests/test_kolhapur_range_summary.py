import unittest
from app.kolhapur_range_summary import get_kolhapur_range_summary
class KolhapurRangeSummaryTests(unittest.TestCase):
    def test_official_range_totals(self):
        r=get_kolhapur_range_summary()
        self.assertEqual(r["district_count"],5)
        self.assertEqual(r["police_station_count"],146)
        self.assertEqual(r["sdpo_count"],34)
    def test_district_filter_and_sp_contact(self):
        r=get_kolhapur_range_summary("Satara")
        self.assertEqual(r["police_station_count"],32)
        self.assertEqual(r["sp_offices"][0]["phone"],"02162-232225")
    def test_unknown_district(self):
        r=get_kolhapur_range_summary("unknown")
        self.assertEqual(r["district_count"],0)
        self.assertEqual(r["police_station_count"],0)
if __name__=="__main__": unittest.main()
