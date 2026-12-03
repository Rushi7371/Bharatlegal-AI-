from pathlib import Path
import unittest


class CourtServicesFrontendContractTests(unittest.TestCase):
    def test_keyword_search_uses_backend_query_parameter_name(self):
        source = (Path(__file__).resolve().parents[1] / "static" / "court-services.html").read_text(encoding="utf-8")
        self.assertIn("[['query','query'],['litigant','litigant'],['advocate','advocate'],['judge','judge']]", source)
        self.assertNotIn("[['query','q'],['litigant','litigant'],['advocate','advocate'],['judge','judge']]", source)


if __name__ == "__main__":
    unittest.main()
