import pytest

from app.court_data.database_config import validate_court_data_database_config


def test_missing_dedicated_database_url_fails_closed():
    with pytest.raises(RuntimeError, match="not configured"):
        validate_court_data_database_config({})


@pytest.mark.parametrize("dsn", [
    "sqlite:///app/data/bharatlegal.sqlite3",
    "mysql://user:pass@db.example/court",
    "https:///court",
    "postgresql://db.example/",
])
def test_non_postgres_or_incomplete_urls_are_rejected(dsn):
    with pytest.raises(RuntimeError):
        validate_court_data_database_config({"COURT_DATA_DATABASE_URL": dsn})


def test_application_database_url_cannot_be_reused():
    dsn = "postgresql://app:secret@db.example/appdb"
    with pytest.raises(RuntimeError, match="must be separate"):
        validate_court_data_database_config({
            "COURT_DATA_DATABASE_URL": dsn,
            "DATABASE_URL": dsn,
        })


def test_valid_dedicated_postgres_url_returns_metadata_without_secrets():
    result = validate_court_data_database_config({
        "COURT_DATA_DATABASE_URL": "postgresql://court_user:topsecret@court-db.example/court_index",
        "DATABASE_URL": "postgresql://app_user:othersecret@app-db.example/app",
    })
    assert result == {
        "configured": "true",
        "driver": "postgresql",
        "host": "court-db.example",
        "database": "court_index",
        "credentials_present": "true",
    }
    assert "topsecret" not in repr(result)
