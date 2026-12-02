"""Gondia Police official organisational-structure station directory."""
SOURCE_URL = "https://gondiapolice.gov.in/organizational-structure"
DISTRICT_SOURCE_URL = "https://gondia.gov.in/en/police/"

# Names and SDPO divisions are transcribed from the official Gondia Police
# organisational structure. The district administration reports 16 stations.
# The organisational page does not publish station-level phone numbers here.
STATIONS = [
    ("Gondia City", "Gondia"),
    ("Gondia Rural", "Gondia"),
    ("Ramnagar", "Gondia"),
    ("Rawanwadi", "Gondia"),
    ("Amgaon", "Amgaon"),
    ("Salekasa", "Amgaon"),
    ("Goregaon", "Amgaon"),
    ("Tiroda", "Tiroda"),
    ("Gangazari", "Tiroda"),
    ("Dawaniwada", "Tiroda"),
    ("Deori", "Deori"),
    ("Duggipar", "Deori"),
    ("Navegaonbandh", "Deori"),
    ("Arjun/Mor", "Deori"),
    ("Keshori", "Deori"),
    ("Chichgad", "Deori"),
]

def search_gondia_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {
            "name": name,
            "district": "Gondia",
            "subdivision": subdivision,
            "source_url": SOURCE_URL,
            "contact_status": "station_phone_not_published_in_organisational_structure",
        }
        for name, subdivision in STATIONS
        if not q or q in f"{name} {subdivision} Gondia".casefold()
    ]
    return {
        "district": "Gondia",
        "count": len(records),
        "published_station_count": len(STATIONS),
        "subdivision_count": 4,
        "records": records,
        "source_urls": [SOURCE_URL, DISTRICT_SOURCE_URL],
        "notice": (
            "The Gondia Police organisational structure lists 16 police stations "
            "under Gondia, Amgaon, Tiroda and Deori subdivisions. The district "
            "administration independently reports 16 police stations. Cyber Police "
            "Station appears separately under DYSP Home and is not included in the "
            "general-station count. Station-level phone numbers are not published "
            "on the organisational page used for this directory."
        ),
    }
