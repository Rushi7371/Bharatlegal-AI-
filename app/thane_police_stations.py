"""Verified sample of police-station names published by Thane District, Government of Maharashtra.

Coverage is intentionally limited to the Thane district webpage's four listed
police organisations. This is not a statewide station directory; check the
source page for current names and jurisdiction before relying on it.
"""
from __future__ import annotations

SOURCE_URL = "https://thane.nic.in/en/police/"
SOURCE_NAME = "Thane District, Government of Maharashtra - Police"
ORGANISATIONS = {
    "Thane City Police": [
        "Thane City", "Naupada", "Rabodi", "Kalwa MIDC", "Mumbra", "Shil-Daighar",
        "Bhiwandi City", "Nizampura", "Shantinagar", "Bhoiwada", "Kongaon",
        "Narpoli Taluka", "Mahatma Phule Chouk", "Bazarpeth", "Kolsewadi",
        "Khadakpada", "Vishnunagar", "Manpada", "Tilaknagar", "Dombiwali",
        "Ulhasnagar", "Central", "Vitthalwadi", "Hill line", "Shivajinagar",
        "Badlapur East", "Badlapur West", "Ambarnath", "Wagale Estate", "Kopari",
        "Shrinagar", "Kapurbawadi", "Kasarwadawali", "Vartaknagar", "Chitalsar",
    ],
    "Navi Mumbai Police": [
        "APMC", "Vashi", "Rabale", "Rabale MIDC", "Koparkhairane", "Sanpada",
        "Turbhe", "Nerul", "NRI", "CBD", "Kharghar", "Panvel", "Panvel Taluka",
        "Taloja", "Kalamboli", "Kamothe", "Khandeshwar", "Uran", "Nhava-Sheva",
        "Mora Sagri",
    ],
    "Mira Bhayandar Police": [
        "Bhayandar", "Kashimira", "Mira Road", "Navghar", "Naya Nagar", "Uttan",
    ],
    "Thane Rural Police": [
        "Bhiwandi Taluka", "Ganeshpuri", "Kalyan Taluka", "Kasara", "Kinhawali",
        "Kulgaon", "Murbad", "Padgha", "Shahapur", "Tokawade", "Vashind",
    ],
}


def search_thane_police_stations(query: str = "", organisation: str = "") -> dict:
    """Search only the station names published on the Thane District police page."""
    needle = (query or "").strip().casefold()
    unit = (organisation or "").strip().casefold()
    rows = []
    for org, names in ORGANISATIONS.items():
        if unit and unit not in org.casefold():
            continue
        for name in names:
            if not needle or needle in name.casefold() or needle in org.casefold():
                rows.append({"station": name, "police_organisation": org, "district": "Thane"})
    return {
        "district": "Thane",
        "count": len(rows),
        "coverage": "published_station_names_on_thane_district_police_page",
        "statewide_directory": False,
        "source_name": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "notice": "This is a limited transcription of names on the Thane District government page, not a live station locator or proof of current jurisdiction. Confirm details with the relevant police organisation.",
        "stations": rows,
    }
