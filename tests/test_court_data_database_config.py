import unittest

from app.court_data.database_config import validate_court_data_database_config


class CourtDataDatabaseConfigTests(unittest.TestCase):
    def test_missing_dedicated_database_url_fails_closed(self):
        with self.assertRaisesRegex(RuntimeError, "not configured"):
            validate_court_data_database_config({})

    def test_non_postgres_or_incomplete_urls_are_rejected(self):
        invalid_dsns = (
            "sqlite:///app/data/bharatlegal.sqlite3",
            "mysql://user:pass@db.example/court",
            "https:///court",
            "postgresql://db.example/",
        )
        for dsn in invalid_dsns:
            with self.subTest(dsn=dsn):
                with self.assertRaises(RuntimeError):
                    validate_court_data_database_config(
                        {"COURT_DATA_DATABASE_URL": dsn}
                    )

    def test_application_database_url_cannot_be_reused(self):
        dsn = "postgresql://app:secret@db.example/appdb"
        with self.assertRaisesRegex(RuntimeError, "must be separate"):
            validate_court_data_database_config({
                "COURT_DATA_DATABASE_URL": dsn,
                "DATABASE_URL": dsn,
            })

    def test_valid_dedicated_postgres_url_returns_metadata_without_secrets(self):
        result = validate_court_data_database_config({
            "COURT_DATA_DATABASE_URL": (
                "postgresql://court_user:topsecret@court-db.example/court_index"
            ),
            "DATABASE_URL": (
                "postgresql://app_user:othersecret@app-db.example/app"
            ),
        })
        self.assertEqual(result, {
            "configured": "true",
            "driver": "postgresql",
            "host": "court-db.example",
            "database": "court_index",
            "credentials_present": "true",
        })
        self.assertNotIn("topsecret", repr(result))


if __name__ == "__main__":
    unittest.main()
