"""Nagpur Rural Police station directory from its official organisational structure."""
SOURCE_URL = "https://nagpurgraminpolice.gov.in/organizational-structure/"
CONTACT_SOURCE_URL = "https://nagpurgraminpolice.gov.in/contact-list/"
HOME_SOURCE_URL = "https://nagpurgraminpolice.gov.in/"

# Station names are transcribed from the current official organisational chart.
# The official homepage's headline metric says 21 stations, while the chart
# visibly names 22 station entries. This source discrepancy is preserved.
STATIONS = [
    ("Ramtek", "Ramtek"),
    ("Deolapar", "Ramtek"),
    ("Aroli", "Ramtek"),
    ("Parshivni", "Ramtek"),
    ("Kanhan", "Kamptee"),
    ("Wadoda", "Kamptee"),
    ("Katol", "Katol"),
    ("Narkhed", "Katol"),
    ("Jalalkheda", "Katol"),
    ("Kondhali", "Katol"),
    ("Butibori", "Nagpur"),
    ("MIDC Bori", "Nagpur"),
    ("Bela", "Nagpur"),
    ("Umred", "Umred"),
    ("Kuhi", "Umred"),
    ("Veltur", "Umred"),
    ("Bhiwapur", "Umred"),
    ("Pachgaon", "Umred"),
    ("Savner", "Savner"),
    ("Kalmeshwar", "Savner"),
    ("Khapa", "Savner"),
    ("Kelwad", "Savner"),
    ("Mohpa", "Savner"),
]

def search_nagpur_rural_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {
            "name": name,
            "district": "Nagpur Rural",
            "subdivision": subdivision,
            "source_url": SOURCE_URL,
            "contact_status": "station_phone_not_published_in_organisational_chart",
        }
        for name, subdivision in STATIONS
        if not q or q in f"{name} {subdivision} Nagpur Rural".casefold()
    ]
    return {
        "district": "Nagpur Rural",
        "count": len(records),
        "published_station_entries": len(STATIONS),
        "official_homepage_headline_station_count": 21,
        "organisational_chart_station_entry_count": len(STATIONS),
        "subdivision_count": 6,
        "records": records,
        "source_urls": [SOURCE_URL, CONTACT_SOURCE_URL, HOME_SOURCE_URL],
        "notice": (
            "Station names and subdivisions are transcribed from Nagpur Rural "
            "Police's organisational chart. The official homepage headline reports "
            "21 total police stations, while the organisational chart names 23 "
            "station entries. This discrepancy is shown rather than silently "
            "reconciled. No station-level public office phone numbers are inferred; "
            "officer mobile numbers on the contact pages are intentionally excluded. "
            "Directory snapshot only; no live FIR/CCTNS records are connected."
        ),
    }
