"""Latur police station directory based on official Latur Police org structure and district contact pages."""
ORG_SOURCE = "https://laturpolice.gov.in/en/about/org-structure"
CONTACT_SOURCES = [
    "https://latur.gov.in/en/public-utility-category/police-station/",
    "https://latur.gov.in/en/public-utility-category/police-station/page/2/",
]
# Names follow the Latur Police organisational-structure page (24 stations).
# Phone numbers are included only where published in the district administration directory.
STATIONS = [
    ("Ahmadpur","02381262034"),
    ("Jalkot","02385276000"),
    ("Kingaon","02381268433"),
    ("Vadhavna",""),
    ("Aurad Shahajani","02384245100"),
    ("Deoni","02385269133"),
    ("Kasar Shirsi","02384262533"),
    ("Nilanga","0238242100"),
    ("Ausa","02383222036"),
    ("Bhada","02383228533"),
    ("Killari","02383223533"),
    ("Chakur","02381252040"),
    ("Renapur","02382233533"),
    ("Shirur Anantpal","02384250033"),
    ("Cyber",""),
    ("Gandhi Chowk","02382242100"),
    ("M.I.D.C.","02382220100"),
    ("Shivaji Nagar","02382243100"),
    ("Vivekanand Chowk",""),
    ("Gategaon","02382276533"),
    ("Latur Rural","02382246211"),
    ("Murud","02382270066"),
    ("Udgir City",""),
    ("Udgir Rural",""),
]

def search_latur_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {
            "name": name,
            "phone": phone,
            "district": "Latur",
            "organisation": "Latur Police",
            "source_url": ORG_SOURCE,
            "phone_source_url": next((url for url in CONTACT_SOURCES if phone and name.casefold() in {
                "ahmadpur": "ahemdpur", "aurad shahajani": "aurad sahajani",
                "kingaon": "kingaon", "kasar shirsi": "kasar sirshi",
                "gategaon": "gategaon", "midc": "midc"
            }.get(name.casefold(), name).casefold()), CONTACT_SOURCES[0]) if phone else None,
            "contact_status": "published_by_district_administration" if phone else "phone_not_listed_in_district_directory",
        }
        for name, phone in STATIONS
        if not q or q in f"{name} {phone} Latur".casefold()
    ]
    return {
        "district": "Latur",
        "count": len(records),
        "published_station_count": len(STATIONS),
        "records": records,
        "source_urls": [ORG_SOURCE, *CONTACT_SOURCES],
        "notice": "The Latur Police organisational-structure page lists 24 police stations across subdivisions. District-administration directory pages publish phone numbers for 19 stations and also include an SDPO Nilanga entry, which is an officer/division listing and is not counted as a police station. Missing phone numbers are left blank; no numbers are inferred. Snapshot only, not live station status or FIR data.",
        "coverage_note": "24 stations from Latur Police org structure; phone numbers only where present in district directory.",
    }
