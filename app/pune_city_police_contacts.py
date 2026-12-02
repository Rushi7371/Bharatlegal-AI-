"""Official Pune City Police public help contacts and control-room directory.

Contact details are published public service channels, not personal records,
station-level FIR feeds, or a guarantee of real-time availability.
"""
SOURCE_URL = "https://www.punepolice.gov.in/ContactUs"
SECONDARY_SOURCE_URL = "https://adc-ecos.enlightcloud.com/1133pmcwebsitev2/s3fs-public/2025-06/flood_control_and_disaster_management_action_plan_2025_0.pdf"
SOURCE_NAME = "Pune City Police official website"
CONTACTS = [
    {"service": "Emergency / main control room", "number": "112 / 100"},
    {"service": "Women helpline", "number": "1091"},
    {"service": "Senior citizens helpline", "number": "1090"},
    {"service": "Childline", "number": "1098"},
    {"service": "Pune City Police WhatsApp", "number": "8975283100"},
    {"service": "Pune City Police public contact", "number": "8975953100"},
    {"service": "Economic Offences Wing senior police inspector", "number": "020-26208285"},
    {"service": "Traffic control room", "number": "020-26664000 / 020-26664800"},
    {"service": "Special branch control room", "number": "020-26208286"},
    {"service": "Crime branch control room", "number": "020-26208295"},
    {"service": "Police headquarters, Shivajinagar", "number": "020-25533382"},
    {"service": "Police motor vehicles department", "number": "020-25533395"},
    {"service": "Wireless communications department", "number": "020-26123669"},
    {"service": "Home Guards department", "number": "020-25536086"},
]


def pune_city_police_contacts() -> dict:
    return {
        "police_organisation": "Pune City Police",
        "district": "Pune",
        "source_name": SOURCE_NAME,
        "source_url": SOURCE_URL,
        "additional_source_url": SECONDARY_SOURCE_URL,
        "count": len(CONTACTS),
        "contacts": [dict(row) for row in CONTACTS],
        "notice": "Public help and departmental control-room numbers. Emergency numbers are not a substitute for contacting the local police station. Departmental numbers are transcribed from Pune Municipal Corporation's 2025 action-plan directory and should be rechecked before operational use.",
        "station_level_directory_available": False,
    }
