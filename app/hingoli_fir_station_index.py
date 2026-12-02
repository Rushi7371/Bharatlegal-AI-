"""Hingoli FIR portal station filters (discovery index; not an official station roster).

The station labels are transcribed from a third-party index of Maharashtra Police
Citizen Portal FIR publication filters. They are useful for in-app discovery but
must not be represented as an authoritative police organisational chart.
"""
DISTRICT_SOURCE_URL = "https://hingoli.nic.in/en/sp-office-hingoli/"
OFFICIAL_POLICE_WEBSITE_URL = "https://hingolipolice.gov.in/"
FIR_PORTAL_INDEX_SOURCE_URL = "https://firsetu.com/maharashtra/hingoli"
STATIONS = [
    "Akhada Balapur", "Aundha Nagnath", "Basamba", "Basmat City",
    "Basmat Rural", "Goregaon", "Hatta", "Hingoli City",
    "Hingoli Cyber Police Station", "Hingoli Rural", "Kalamnuri",
    "Kurunda", "Narsi", "Senagaon",
]

def search_hingoli_fir_station_index(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {
            "name": name,
            "district": "Hingoli",
            "record_type": "third_party_indexed_fir_portal_station_filter",
            "official_station_status": "not_independently_verified",
            "source_url": FIR_PORTAL_INDEX_SOURCE_URL,
            "official_district_source": DISTRICT_SOURCE_URL,
        }
        for name in STATIONS
        if not q or q in f"{name} Hingoli".casefold()
    ]
    return {
        "district": "Hingoli",
        "count": len(records),
        "indexed_filter_count": len(STATIONS),
        "records": records,
        "source_urls": [FIR_PORTAL_INDEX_SOURCE_URL, DISTRICT_SOURCE_URL, OFFICIAL_POLICE_WEBSITE_URL],
        "notice": (
            "These 14 labels are transcribed from a third-party index of FIR publication "
            "filters, not from an official Hingoli Police station roster. They are not a "
            "count of all police stations and do not prove that a record exists for every "
            "station. Official police organisational status, jurisdiction and contacts "
            "remain unverified; no phone numbers or live FIR data are supplied."
        ),
    }
