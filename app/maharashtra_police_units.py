"""Published Maharashtra police unit directory from the state citizen portal.

This is a directory of unit-level official websites, not a station-wise directory
or a live FIR database. Names and website strings are transcribed from the
Maharashtra Police citizen portal unit-websites page; verify current ownership
and contact details at source before relying on them.
"""
from __future__ import annotations

SOURCE_URL = "https://citizen.mahapolice.gov.in/Citizen/MH/unit_websites.aspx"
SOURCE_NAME = "Maharashtra Police - Services for Citizen (CCTNS unit websites)"
UNITS = [
    ("Br. Mumbai Commissionerate", "mumbaipolice.maharashtra.gov.in"),
    ("Navi Mumbai", "www.navimumbaipolice.gov.in"),
    ("Thane City", "www.thanepolice.gov.in"),
    ("Pune City", "www.punepolice.gov.in"),
    ("Solapur City", "solapurcitypolice.gov.in"),
    ("Aurangabad City", "aurangabadcitypolice.gov.in"),
    ("Mumbai Railway", "www.mumbairlypolice.gov.in"),
    ("Amravati City", "www.amravaticitypolice.gov.in"),
    ("Nagpur City", "www.nagpurpolice.gov.in"),
    ("Nashik City", "www.nashikpolice.com"),
    ("Raigad", "www.raigadpolice.gov.in"),
    ("Ratnagiri", "www.ratnagiripolice.gov.in"),
    ("Sindhudurg", "www.sindhudurgpolice.gov.in"),
    ("Palghar", "www.palgharpolice.gov.in"),
    ("Pune Rural", "www.puneruralpolice.gov.in"),
    ("Akola", "www.www.akolapolice.gov.in"),
    ("Washim", "www.washimpolice.gov.in"),
    ("Buldhana", "www.buldhanapolice.gov.in"),
    ("Yavatmal", "www.yavatmalpolice.gov.in/"),
    ("Nagpur Rural", "www.nagpurgraminpolice.gov.in"),
    ("Wardha", "www.wardhapolice.gov.in"),
    ("Satara", "www.satarapolice.gov.in"),
    ("Solapur Rural", "www.solapurpolice.gov.in"),
    ("Kolhapur", "www.kolhapurpolice.gov.in"),
    ("Nashik Rural", "www.nashikruralpolice.gov.in"),
    ("Aurangabad Rural", "www.aurangabadruralpolice.gov.in"),
    ("Jalna", "www.jalnapolice.gov.in"),
    ("Beed", "www.beedpolice.gov.in"),
    ("Osmanabad", "www.osmanabadpolice.gov.in"),
    ("Parbhani", "www.parbhanipolice.gov.in"),
    ("Chandrapur", "www.chandrapurpolice.gov.in"),
    ("Gondia", "www.gondiapolice.gov.in"),
    ("Railway Nagpur", "www.nagpurrailwaypolice.gov.in"),
    ("Amravati Rural", "www.amravatiruralpolice.gov.in"),
    ("Dhule", "www.dhulepolice.gov.in"),
    ("Jalgaon", "www.jalgaonpolice.gov.in"),
    ("Thane Rural", "www.thaneruralpolice.org"),
    ("Nandurbar", "www.nandurbarpolice.in; www.nandurbarpolice.gov.in"),
    ("Ahmadnagar", "www.ahmednagarpolice.org/wp; www.ahmednagardistpolice.gov.in"),
    ("Nanded", "www.nandedpolice.in; www.nandedpolice.gov.in"),
    ("Latur", "www.laturpolice.com"),
    ("Hingoli", "www.hingolipolice.org"),
    ("Gadchiroli", "www.gadchirolipolice.org; gadchirolipolice.gov.in"),
    ("Railway Pune", "www.punerailwaypolice.org; www.punerailwaypolice.gov.in"),
    ("Sangli", "www.www.sanglipolice.org"),
    ("Bhandara", "www.bhandarapolice.org"),
]


def list_maharashtra_police_units(query: str = "") -> dict:
    """Return a searchable copy of the published unit-level website directory."""
    needle = (query or "").strip().casefold()
    rows = [
        {"unit": name, "published_websites": websites.split("; ")}
        for name, websites in UNITS
        if not needle or needle in name.casefold() or needle in websites.casefold()
    ]
    return {
        "jurisdiction": "Maharashtra",
        "count": len(rows),
        "directory_type": "police_unit_websites",
        "station_level_coverage": False,
        "live_fir_data_connected": False,
        "source_name": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "organisational_context": {
            "source_name": "Home Department, Government of Maharashtra - Police Organization of Maharashtra",
            "source_url": "https://home.maharashtra.gov.in/en/organization/police-organization-of-maharashtra/",
            "reported_total_units": 104,
            "reported_police_districts": 36,
            "reported_railway_police_districts": 4,
            "reported_police_stations": 1165,
            "note": "Statewide organisational figures from the Home Department page; these are not a count of entries in this unit-website directory.",
        },
        "notice": (
            "This is an in-app copy of published unit-level website references, "
            "not a complete police-station list, live FIR index, or confirmation "
            "that every listed website is currently operational."
        ),
        "units": rows,
    }
