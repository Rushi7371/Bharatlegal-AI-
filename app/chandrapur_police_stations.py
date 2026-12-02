"""Chandrapur Police station directory from official police and district pages."""
SOURCE_URL = "https://chandrapurpolice.gov.in/subdivoff"
PHONE_SOURCE_URL = "https://chanda.nic.in/en/police/"

# Current station names and subdivision groupings from Chandrapur Police.
# Public office telephone numbers are added only where the district government
# directory has a clear matching station entry.
STATIONS = [
    ("Chandrapur", "Chandrapur", "07172-252200"),
    ("Ramnagar", "Chandrapur", "07172-253200"),
    ("Durgapur", "Chandrapur", "07172-265630"),
    ("Ghuggus", "Chandrapur", "07172-285025"),
    ("Padoli", "Chandrapur", ""),
    ("Warora", "Warora", "07176-282093"),
    ("Bhadravati", "Warora", "07175-265093"),
    ("Majari", "Warora", "07175-280154"),
    ("Mul", "Mul", "07174-220227"),
    ("Saoli", "Mul", ""),
    ("Pathari", "Mul", ""),
    ("Pombhurna", "Mul", "07171-265527"),
    ("Gondpipari", "Mul", "07170-220033"),
    ("Umari Potdar", "Mul", ""),
    ("Bramhapuri", "Bramhapuri", "07177-272002"),
    ("Nagbhid", "Bramhapuri", "07177-240030"),
    ("Talodhi", "Bramhapuri", ""),
    ("Sindewahi", "Bramhapuri", "07178-288227"),
    ("Rajura", "Rajura", "07173-222128"),
    ("Lathi", "Rajura", ""),
    ("Virur", "Rajura", "07173-255164"),
    ("Kothari", "Rajura", "07172-244125"),
    ("Dhaba", "Rajura", "07171-256740"),
    ("Ballarshah", "Rajura", "07172-240327"),
    ("Gadchandur", "Gadchandur", "07171-246538"),
    ("Korpana", "Gadchandur", ""),
    ("Jiwati", "Gadchandur", "07173-258148"),
    ("Patan", "Gadchandur", ""),
    ("Tekamandwa", "Gadchandur", ""),
    ("Pittiguda", "Gadchandur", ""),
    ("Bhari", "Gadchandur", ""),
    ("Wani Camp", "Gadchandur", ""),
]

def search_chandrapur_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {
            "name": name,
            "district": "Chandrapur",
            "subdivision": subdivision,
            "phone": phone or None,
            "source_url": SOURCE_URL,
            "phone_source_url": PHONE_SOURCE_URL if phone else None,
            "contact_status": (
                "public_office_number_listed_by_district_government"
                if phone else "station_phone_not_matched_in_district_directory"
            ),
        }
        for name, subdivision, phone in STATIONS
        if not q or q in f"{name} {subdivision} Chandrapur {phone}".casefold()
    ]
    return {
        "district": "Chandrapur",
        "count": len(records),
        "published_station_entries": len(STATIONS),
        "subdivision_count": 6,
        "records": records,
        "source_urls": [SOURCE_URL, PHONE_SOURCE_URL],
        "notice": (
            "Station names and subdivision groupings are taken from the current "
            "Chandrapur Police subdivision page. Public office numbers are shown "
            "only where a clear station match exists in the Chandrapur District "
            "Government police directory. Some official district pages list other "
            "subdivisions and historical/alternate spellings differently; verify "
            "jurisdiction and contact numbers before operational use. Directory "
            "snapshot only; no live FIR/CCTNS records are connected."
        ),
    }
