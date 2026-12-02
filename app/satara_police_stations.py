"""Verified partial Satara police station contact directory.
Source: official Satara Police important-contacts page.
Only rows exposed in the source snapshot are included; not a complete district roster.
"""
SOURCE_URL = "https://shivank.satarapolice.gov.in/imp-contacts"
STATIONS = [
 ("Satara City","02162230580"),
 ("Shahupuri","02162252333"),
 ("Satara Taluka","02162233949, 02162238607"),
 ("Borgaon","02162265233"),
 ("Koregaon","02163220233"),
 ("Rahimatpur","02163230233"),
]
def search_satara_police_stations(query: str = "") -> dict:
    q=query.strip().casefold()
    records=[{"name":n,"district":"Satara","record_type":"police_station",
              "phone":p,"email":None,"source_url":SOURCE_URL,
              "verification_status":"official_satara_police_important_contacts"}
             for n,p in STATIONS if not q or q in n.casefold()]
    return {"district":"Satara","count":len(records),"records":records,
            "official_district_station_count":32,"source_urls":[SOURCE_URL],
            "notice":"Partial contact snapshot only. The official Kolhapur Range page reports 32 Satara stations; this module contains six station rows visible in the inspected official contact listing, not a complete directory."}
