from app.hingoli_fir_station_index import search_hingoli_fir_station_index


def test_hingoli_index_returns_sourced_labels_and_caveat():
    result = search_hingoli_fir_station_index()
    assert result["count"] == 14
    assert result["indexed_filter_count"] == 14
    assert any(x["name"] == "Hingoli City" for x in result["records"])
    assert all(x["official_station_status"] == "not_independently_verified" for x in result["records"])
    assert "not an official Hingoli Police station roster" in result["notice"]


def test_hingoli_index_search_is_case_insensitive():
    result = search_hingoli_fir_station_index("basmat")
    assert {x["name"] for x in result["records"]} == {"Basmat City", "Basmat Rural"}


def test_hingoli_index_does_not_claim_live_fir_records():
    result = search_hingoli_fir_station_index("not-a-station")
    assert result["count"] == 0
    assert "no phone numbers or live FIR data" in result["notice"]
