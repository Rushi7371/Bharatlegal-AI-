"""Nandurbar Police official organisational structure and station contact pages."""
ORG_SOURCE_URL = "https://nandurbar.mahapolice.gov.in/en/about/org-structure"
STATION_SOURCE_URLS = [
    "https://nandurbar.mahapolice.gov.in/en/about/jurisdiction-map/529e3b70-bdd0-4f1a-96cd-a114ff4ef2ae",
    "https://nandurbar.mahapolice.gov.in/en/about/jurisdiction-map/766f6dec-854f-4239-ade6-80e5fec4126d",
    "https://nandurbar.mahapolice.gov.in/en/about/jurisdiction-map/0aa1d103-203e-432f-897a-1788db6b6ac9",
    "https://nandurbar.mahapolice.gov.in/en/about/jurisdiction-map/d00866c0-a4bf-43af-88c0-54fa469497c9",
    "https://nandurbar.mahapolice.gov.in/en/about/jurisdiction-map/d35cb12f-4bcf-4ad8-a3b6-fbadbdd2888f",
    "https://nandurbar.mahapolice.gov.in/en/about/jurisdiction-map/24130a76-b844-4388-ba6c-4344d09a3aa0",
    "https://nandurbar.mahapolice.gov.in/en/about/jurisdiction-map/c22099d6-e2ba-408d-93b0-8a2e89ca0e18",
    "https://nandurbar.mahapolice.gov.in/en/about/jurisdiction-map/fbb0ed68-a3d2-42af-9e9d-98b0c2a02dc3",
    "https://nandurbar.mahapolice.gov.in/en/about/jurisdiction-map/cbe90dbf-1beb-4227-9934-a322a46beed4",
    "https://nandurbar.mahapolice.gov.in/en/about/jurisdiction-map/9a1ac117-5650-4494-8d8e-ba9c4292b3ff",
    "https://nandurbar.mahapolice.gov.in/en/about/jurisdiction-map/2748c2e8-1893-4386-b8c7-b5df094dc1b0",
    "https://nandurbar.mahapolice.gov.in/en/about/jurisdiction-map/90180161-3902-445d-bfa2-0b2ece11f3a6",
]
# Names and SDPO grouping follow the official organisational chart.
# Only fixed official landlines and station email addresses are transcribed.
STATIONS = [
    ("Nandurbar City", "Nandurbar", "02564222200", "pi.nandurbarcity@mahapolice.gov.in", "Viral Vihar, Nandurbar, Maharashtra - 425412"),
    ("Nandurbar Taluka", "Nandurbar", "02564222421", "pi.nandurbartaluka@mahapolice.gov.in", "Nandurbar, Maharashtra - 425412"),
    ("Upanagar", "Nandurbar", "02564235500", "pi.upanagarndb@mahapolice.gov.in", "Nandurbar, Maharashtra - 425412"),
    ("Visarwadi", "Nandurbar", "02569240222", "api.visarwadi@mahapolice.gov.in", "Visarwadi, Dist. Nandurbar, Maharashtra - 425426"),
    ("Nawapur", "Nandurbar", "02569250333", "pi.nawapur@mahapolice.gov.in", "Kacheri Road, Nawapur, Dist. Nandurbar, Maharashtra - 415294"),
    ("Shahada", "Shahada", "02565223333", "pi.shahada@mahapolice.gov.in", "Shahada, Dist. Nandurbar, Maharashtra - 425406"),
    ("Sarangkheda", "Shahada", "02565233233", "api.sarankheda@mahapolice.gov.in", "Sarangkheda, Dist. Nandurbar, Maharashtra - 425410"),
    ("Mhasawad", "Shahada", "02565255238", "api.mhasawad@mahapolice.gov.in", "Mhasawad, Dist. Nandurbar, Maharashtra - 425432"),
    ("Dhadgaon", "Shahada", "02595220233", "pi.dhadgaon@mahapolice.gov.in", "Dhadgaon, Dist. Nandurbar, Maharashtra - 425414"),
    ("Akkalkuva", "Akkalkuva", "02567252233", "pi.akkalkuwa@mahapolice.gov.in", "Akkalkuva, Dist. Nandurbar, Maharashtra - 425415"),
    ("Taloda", "Akkalkuva", "02567232333", "pi.taloda@mahapolice.gov.in", "Taloda, Dist. Nandurbar, Maharashtra - 425413"),
    ("Molgi", "Akkalkuva", "02567248233", "api.molgi@mahapolice.gov.in", "Molgi, Dist. Nandurbar, Maharashtra - 425452"),
]

def search_nandurbar_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {"name": name, "district": "Nandurbar", "subdivision": subdivision,
         "phone": phone, "email": email, "address": address,
         "source_url": ORG_SOURCE_URL, "contact_source_url": STATION_SOURCE_URLS[i],
         "contact_status": "official_station_page_published_landline_and_email"}
        for i, (name, subdivision, phone, email, address) in enumerate(STATIONS)
        if not q or q in f"{name} {subdivision} {phone} {email} {address} Nandurbar".casefold()
    ]
    return {
        "district": "Nandurbar", "count": len(records),
        "published_station_count": len(STATIONS), "records": records,
        "source_urls": [ORG_SOURCE_URL, *STATION_SOURCE_URLS],
        "notice": (
            "The official organisational chart lists 12 general police stations across "
            "Nandurbar, Shahada and Akkalkuva subdivisions. Cyber Police and specialist "
            "branches are listed separately and are not included in the 12. Only fixed "
            "landlines and station email addresses published on individual official "
            "station pages are included; officer mobile numbers are intentionally omitted. "
            "Directory snapshot, not a live FIR/CCTNS feed."
        ),
    }
