import unittest
from app.court_data.bombay_high_court import BombayHighCourtConnector
from app.court_data.connectors import ConnectorNotConfigured

class BombayHighCourtConnectorTests(unittest.TestCase):
    def test_no_fetch_function_fails_closed(self):
        with self.assertRaises(ConnectorNotConfigured):
            BombayHighCourtConnector().fetch_record("HC/123/2025")

    def test_fixture_record_is_normalised(self):
        fixture = {
            "record_id": "HC/123/2025",
            "document_type": "judgment",
            "source_url": "https://bombayhighcourt.gov.in/judgment/123",
            "title": "Fixture judgment",
        }
        connector = BombayHighCourtConnector(lambda record_id: fixture)
        result = connector.fetch_record("HC/123/2025")
        self.assertEqual(result["court_name"], "Bombay High Court")
        self.assertEqual(result["jurisdiction"], "Maharashtra")
        self.assertEqual(result["record_id"], "HC/123/2025")

    def test_rejects_non_official_host(self):
        fixture = {
            "record_id": "1", "document_type": "order",
            "source_url": "https://example.com/order/1",
        }
        connector = BombayHighCourtConnector(lambda record_id: fixture)
        with self.assertRaises(ValueError):
            connector.fetch_record("1")

    def test_rejects_record_id_mismatch(self):
        fixture = {
            "record_id": "2", "document_type": "order",
            "source_url": "https://bombayhighcourt.gov.in/order/2",
        }
        connector = BombayHighCourtConnector(lambda record_id: fixture)
        with self.assertRaises(ValueError):
            connector.fetch_record("1")

if __name__ == "__main__":
    unittest.main()
