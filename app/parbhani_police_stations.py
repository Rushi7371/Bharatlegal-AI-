"""Parbhani police-station directory from the official Parbhani Police website."""
SOURCE_URL = "https://parbhanipolice.gov.in/police/en"

# Names are transcribed from the official website's "Search Policestation"
# selector. The website does not expose station phone numbers in that list,
# so no numbers are inferred or copied from personnel posting records.
STATIONS = [
    "Nanalpeth",
    "New Mondha",
    "Kotwali",
    "Parbhani Rural",
    "Daithana",
    "Tadkalas",
    "Jintur",
    "Bori",
    "Selu",
    "Pathri",
    "Manwath",
    "Gangakhed",
    "Sonpeth",
    "Pimpaldari",
    "Purna",
    "Palam",
    "Charthana",
    "Bamani",
    "Chudawa",
]

def search_parbhani_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {
            "name": name,
            "district": "Parbhani",
            "organisation": "Parbhani Police",
            "source_url": SOURCE_URL,
            "contact_status": "station_phone_not_published_in_directory",
        }
        for name in STATIONS
        if not q or q in f"{name} Parbhani".casefold()
    ]
    return {
        "district": "Parbhani",
        "count": len(records),
        "published_station_count": len(STATIONS),
        "records": records,
        "source_urls": [SOURCE_URL],
        "notice": "The official Parbhani Police website's Search Policestation selector lists 19 stations. This is a directory snapshot, not live station status or FIR data. Station-specific phone numbers are not published in this selector and are intentionally left unavailable.",
    }
