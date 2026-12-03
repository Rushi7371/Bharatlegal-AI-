"""Official Raigad Police organisational station directory.

Names are transcribed from the Raigad Police organisational-structure page.
The official website also reports 29 police stations; the page's visible
station list contains 28 named entries, so the module preserves that mismatch
instead of inventing a 29th name.
"""
SOURCE_URL = "https://www.raigadpolice.gov.in/en/organisational-structure"
OFFICIAL_STATION_COUNT = 29
STATIONS_BY_SUBDIVISION = {
    "Alibag": ["Alibag", "Murud", "Mandwa Coastal", "Revdanda"],
    "Roha": ["Roha", "Pali", "Nagothane", "Kolad"],
    "Shriwardhan": ["Shriwardhan", "Dighi Coastal", "Mhasala"],
    "Mangaon": ["Mangaon", "Goregaon", "Tala"],
    "Mahad": ["Mahad City", "Mahad Taluka", "Mahad MIDC", "Poladpur"],
    "Pen": ["Pen", "Vadkhal", "Poynad", "Dadar Coastal"],
    "Khalapur": ["Khalapur", "Khopoli", "Rasayani"],
    "Karjat": ["Karjat", "Neral", "Matheran"],
}


def search_raigad_police_stations(query: str = "") -> dict:
    needle = (query or "").strip().casefold()
    records = [
        {
            "name": name,
            "station": name,
            "district": "Raigad",
            "police_organisation": "Raigad Police",
            "subdivision": subdivision,
            "record_type": "official_police_station_directory_entry",
            "source_url": SOURCE_URL,
        }
        for subdivision, names in STATIONS_BY_SUBDIVISION.items()
        for name in names
        if not needle or needle in name.casefold() or needle in subdivision.casefold()
    ]
    return {
        "district": "Raigad",
        "count": len(records),
        "listed_station_count": sum(map(len, STATIONS_BY_SUBDIVISION.values())),
        "official_reported_station_count": OFFICIAL_STATION_COUNT,
        "subdivisions": len(STATIONS_BY_SUBDIVISION),
        "records": records,
        "source_urls": [SOURCE_URL],
        "notice": (
            "Names are transcribed from the official Raigad Police organisational "
            "structure. The page lists 28 station names while the official "
            "modernisation page reports 29 stations; one station is therefore "
            "not named in this list. Confirm current jurisdiction and contacts "
            "with Raigad Police."
        ),
    }
