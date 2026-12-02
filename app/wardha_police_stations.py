"""Wardha Police station contact directory from the official Wardha Police website."""
SOURCE_URL = "https://wardhapolice.gov.in/contact.php?lang=en"
STATION_DETAIL_SOURCE_URL = "https://wardhapolice.gov.in/home-engage.php?lang=en"

# The Wardha Police district telephone directory lists these 19 police stations.
# Four SDPO office entries in the same table are intentionally excluded.
STATIONS = [
    ("Hinganghat", "9309044100"),
    ("Wadner", "8983022675"),
    ("Sindi", "7218758677"),
    ("Allipur", "8308840229"),
    ("Arvi", "9049148875"),
    ("Ashti", "9665697824"),
    ("Dahegaon", "7083711969"),
    ("Deoli", "8888853983"),
    ("Girad", "9850819002"),
    ("Karanja", "9823287884"),
    ("Kharangana", "9594940509"),
    ("Pulgaon", "9404262375"),
    ("Samudrapur", "9823377857"),
    ("Talegaon", "8010983298"),
    ("Wardha City", "8888813735"),
    ("Ramnagar", "9970333387"),
    ("Sawangi", "9823890461"),
    ("Sewagram", "9923005074"),
    ("Seloo", "7304210724"),
]

def search_wardha_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {
            "name": name,
            "district": "Wardha",
            "phone": phone,
            "source_url": SOURCE_URL,
            "contact_status": "public_station_contact_number_listed_by_wardha_police",
        }
        for name, phone in STATIONS
        if not q or q in f"{name} Wardha {phone}".casefold()
    ]
    return {
        "district": "Wardha",
        "count": len(records),
        "published_station_entries": len(STATIONS),
        "records": records,
        "source_urls": [SOURCE_URL, STATION_DETAIL_SOURCE_URL],
        "notice": (
            "Wardha Police's district telephone directory lists 19 police stations "
            "and four SDPO office entries. This dataset includes only the 19 police "
            "stations and excludes SDPO offices. Numbers are reproduced as published "
            "in the station directory. Verify before operational use. Directory "
            "snapshot only; no live FIR/CCTNS records are connected."
        ),
    }
