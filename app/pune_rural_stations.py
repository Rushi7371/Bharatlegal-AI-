"""Pune Rural Police station directory transcribed from the official website.

The source publishes 34 station entries and contact numbers. This is a directory
snapshot, not a live availability, FIR feed, or jurisdiction determination.
"""
from __future__ import annotations

SOURCE_URL = "https://puneruralpolice.gov.in/en/about/jurisdiction-map"
SOURCE_NAME = "Pune Rural Police - Police Stations & Jurisdiction"
STATIONS = [
    ("Alephata", "02132263033"),
    ("Baramati City", "02112224333"),
    ("Baramati Taluka", "02112243433"),
    ("Bhigvan", "02118246233"),
    ("Bhor", "02113222533"),
    ("Cyber", "02025654616"),
    ("Daund", "02117262333"),
    ("Ghodegaon", "02133244133"),
    ("Haveli", "02024392733"),
    ("Indapur", "02118223333"),
    ("Jejuri", "02115253129"),
    ("Junnar", "02132222033"),
    ("Kamshet", "02114262440"),
    ("Khed", "02135222033"),
    ("Lonavala City", "02114273033"),
    ("Lonavala Rural", "02114273036"),
    ("Malegaon", "02112254318"),
    ("Manchar", "02133223159"),
    ("Narayangaon", "02132242033"),
    ("Otur", "02132264250"),
    ("Pargaon", "02133284355"),
    ("Paud", "02022943233"),
    ("Rajgad", "02113272233"),
    ("Ranjangaon", "02138232139"),
    ("Saswad", "02115222333"),
    ("Shikrapur", "02137286333"),
    ("Shirur", "02138222139"),
    ("Supa", "02112202033"),
    ("Uruli Kanchan", "02026926287"),
    ("Vadgaon Maval", "02114235333"),
    ("Vadgaon Nimbalkar", "02112272133"),
    ("Velhe", "02130221233"),
    ("Walchandnagar", "02118272350"),
    ("Yavat", "02119274233"),
]


def search_pune_rural_stations(query: str = "") -> dict:
    needle = (query or "").strip().casefold()
    rows = [
        {"station": name, "phone": phone, "police_organisation": "Pune Rural Police", "district": "Pune"}
        for name, phone in STATIONS
        if not needle or needle in name.casefold()
    ]
    return {
        "district": "Pune",
        "police_organisation": "Pune Rural Police",
        "count": len(rows),
        "coverage": "official_pune_rural_police_station_directory",
        "statewide_directory": False,
        "source_name": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "notice": "Transcribed from the official Pune Rural Police station directory. This is not Pune City or Pimpri-Chinchwad coverage, not a live FIR feed, and not a legal determination of station jurisdiction. Confirm current contact details with Pune Rural Police.",
        "stations": rows,
    }
