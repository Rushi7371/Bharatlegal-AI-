"""Solapur Rural named police-station snapshot from official RTI disclosures.

Station names are taken from the Solapur Rural Police RTI index (Feb-Mar 2025).
This is a partial published snapshot, not a complete 25-station census.
"""
SOURCE_URL = "https://solapurpolice.gov.in/en/citizen/rti"
RANGE_URL = "https://kolhapurrange.mahapolice.gov.in/en/about/jurisdiction-map"
STATIONS = [
    "Sangola",
    "Barshi City",
    "Pandharpur Rural",
    "Pandharpur Taluka",
    "Akluj",
    "Solapur Taluka",
    "Malshiras",
    "Karmala",
    "Pangari",
    "Kamati",
    "Mohol",
    "Barshi Taluka",
    "Karkamb",
]

def search_solapur_rural_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {
            "name": name,
            "district": "Solapur Rural",
            "record_type": "police_station",
            "phone": None,
            "email": None,
            "source_url": SOURCE_URL,
            "verification_status": "named_in_official_solapur_rural_rti_index",
        }
        for name in STATIONS
        if not q or q in name.casefold()
    ]
    return {
        "district": "Solapur Rural",
        "count": len(records),
        "records": records,
        "official_district_station_count": 25,
        "source_urls": [SOURCE_URL, RANGE_URL],
        "notice": (
            "Partial named-station snapshot derived from Solapur Rural Police RTI "
            "disclosures dated February-March 2025. The Kolhapur Range currently "
            "reports 25 Solapur Rural stations; this snapshot includes only 13 names "
            "visible in the inspected RTI index. No phone or email is inferred."
        ),
    }
