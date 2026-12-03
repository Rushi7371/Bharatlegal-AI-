from pathlib import Path
import unittest


class CourtServicesFrontendContractTests(unittest.TestCase):
    def test_keyword_search_maps_visible_input_to_backend_query_parameter(self):
        source = (Path(__file__).resolve().parents[1] / "static" / "court-services.html").read_text(encoding="utf-8")
        self.assertIn('<input id="q"', source)
        self.assertIn("[['q','query'],['litigant','litigant'],['advocate','advocate'],['judge','judge']]", source)
        self.assertNotIn("[['query','query'],['litigant','litigant'],['advocate','advocate'],['judge','judge']]", source)


if __name__ == "__main__":
    unittest.main()
