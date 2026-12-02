"""Official Pune City Police public help contacts and source metadata.

These are public help channels, not police-station direct lines or an FIR feed.
"""
SOURCE_URL = "https://www.punepolice.gov.in/"
SOURCE_NAME = "Pune City Police official website"
CONTACTS = [
    {"service": "Police emergency / control room", "number": "112 / 100"},
    {"service": "Women helpline", "number": "1091"},
    {"service": "Senior citizens helpline", "number": "1090"},
    {"service": "Childline", "number": "1098"},
    {"service": "Pune City Police WhatsApp", "number": "8975283100"},
    {"service": "Pune City Police public contact", "number": "8975953100"},
]


def pune_city_police_contacts() -> dict:
    return {
        "police_organisation": "Pune City Police",
        "district": "Pune",
        "source_name": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "count": len(CONTACTS),
        "contacts": [dict(row) for row in CONTACTS],
        "notice": "Public help contacts transcribed from the Pune City Police official website. Emergency numbers are not a substitute for contacting the local police station. Confirm numbers on the official website before use.",
        "station_level_directory_available": False,
    }
