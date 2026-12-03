"""Solapur City police station references from public government sources.

The municipal contact page names five city stations; an NIC-hosted iRAD page
names seven. They are retained as source-specific references, not merged into
a claim of a complete or current station roster.
"""
MUNICIPAL_SOURCE_URL = "https://www.solapurcorporation.gov.in/contact_us/department_contact"
NIC_SOURCE_URL = "https://sites.google.com/view/iradsolapur/police-dept/solapur-city-police-dept"
STATE_SMART_STATION_URL = "https://www.mahapolice.gov.in/uploads/smart_stations/solapur.pdf"

MUNICIPAL_CONTACT_STATIONS = [
    ("Fojdar Chawdi", "0217-2744621"),
    ("Bijapur Naka", "0217-2744651"),
    ("Jail Road", "0217-2744631"),
    ("Sadar Bazaar", "0217-2744641"),
    ("Salgar Wasti", "0217-2744661"),
]
NIC_IRAD_STATIONS = [
    "Faujdar Chawadi",
    "Jail Road",
    "Jodbhavi Peth",
    "MIDC",
    "Sadar Bazar",
    "Salgar Wasti",
    "Vijapur Naka",
]


def search_solapur_city_station_references(query: str = "") -> dict:
    needle = (query or "").strip().casefold()
    municipal = [
        {
            "name": name,
            "phone": phone,
            "record_type": "municipal_public_contact_listing",
            "source_url": MUNICIPAL_SOURCE_URL,
        }
        for name, phone in MUNICIPAL_CONTACT_STATIONS
        if not needle or needle in name.casefold()
    ]
    nic = [
        {
            "name": name,
            "record_type": "nic_hosted_irad_station_reference",
            "source_url": NIC_SOURCE_URL,
        }
        for name in NIC_IRAD_STATIONS
        if not needle or needle in name.casefold()
    ]
    return {
        "district": "Solapur",
        "police_organisation": "Solapur City Police",
        "count": len(municipal) + len(nic),
        "municipal_contact_count": len(municipal),
        "nic_irad_reference_count": len(nic),
        "station_roster_complete": False,
        "live_fir_connected": False,
        "sources": [
            {"name": "Solapur Municipal Corporation department contacts", "url": MUNICIPAL_SOURCE_URL},
            {"name": "NIC-hosted Solapur iRAD page", "url": NIC_SOURCE_URL},
            {"name": "Maharashtra Police Smart Police Station - Solapur City", "url": STATE_SMART_STATION_URL},
        ],
        "stations": municipal + nic,
        "notice": (
            "These are two source-specific public station references. Municipal contacts "
            "name five stations; the NIC-hosted iRAD page names seven. Similar spellings "
            "are not automatically deduplicated and no source establishes a complete, "
            "current Solapur City station roster. The Maharashtra Police smart-station "
            "PDF is a facility document, not a station census. No live FIR/CCTNS data."
        ),
    }
