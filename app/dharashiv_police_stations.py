"""Dharashiv police-station directory from the official police organisational chart and contact page."""
ORG_SOURCE = "https://dharashiv.mahapolice.gov.in/en/about/org-structure"
CONTACT_SOURCE = "https://dharashiv.mahapolice.gov.in/en/about/contact"

# The organisational chart lists 18 police stations across five subdivisions.
# Cyber Police Station is shown separately under a specialist branch and is not
# silently added to the 18-station subdivision count.
STATIONS = [
    ("Anandnagar", "02472223203", "Dharashiv"),
    ("Dharashiv City", "02472222100", "Dharashiv"),
    ("Dharashiv Rural", "02472223303", "Dharashiv"),
    ("Bembli", "02472235033", "Dharashiv"),
    ("Dhoki", "02472232033", "Dharashiv"),
    ("Kalamb", "02473262133", "Kalamb"),
    ("Shiradhon", "02473261033", "Kalamb"),
    ("Yermala", "02473266170", "Kalamb"),
    ("Bhoom", "02478272033", "Bhoom"),
    ("Washi", "02478276033", "Bhoom"),
    ("Paranda", "02477232026", "Bhoom"),
    ("Ambi", "02478271033", "Bhoom"),
    ("Tuljapur", "02472242028", "Tuljapur"),
    ("Naldurg", "02471246033", "Tuljapur"),
    ("Tamalwadi", "02471265004", "Tuljapur"),
    ("Omerga", "02475252100", "Omerga"),
    ("Murum", "02475256133", "Omerga"),
    ("Lohara", "2475266533", "Omerga"),
]

def search_dharashiv_police_stations(query: str = "") -> dict:
    q = query.strip().casefold()
    records = [
        {
            "name": name,
            "phone": phone,
            "subdivision": subdivision,
            "district": "Dharashiv",
            "organisation": "Dharashiv Police",
            "source_url": ORG_SOURCE,
            "phone_source_url": CONTACT_SOURCE,
            "contact_status": "published_on_official_police_contact_page",
        }
        for name, phone, subdivision in STATIONS
        if not q or q in f"{name} {phone} {subdivision} Dharashiv".casefold()
    ]
    return {
        "district": "Dharashiv",
        "count": len(records),
        "published_station_count": len(STATIONS),
        "records": records,
        "source_urls": [ORG_SOURCE, CONTACT_SOURCE],
        "notice": "The official Dharashiv Police organisational chart lists 18 police stations across five subdivisions. The contact page contains unrelated Thane Rural staff rows; only the 18 stations named in the Dharashiv organisational chart are included. Cyber Police Station is listed separately under specialist branches and is not added to this 18-station count. Phone numbers are transcribed from the official Dharashiv Police contact page. Snapshot only; not live station status or FIR data.",
    }
