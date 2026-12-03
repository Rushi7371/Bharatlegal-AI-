"""Ratnagiri Police station directory from the district administration's two-page list."""
SOURCE_URLS = [
    "https://ratnagiri.gov.in/en/public-utility-category/police-stations/",
    "https://ratnagiri.gov.in/en/public-utility-category/police-stations/page/2/",
]
ROWS = [
("Alore-Shirgav","02355-230033"),("Bankot","02350-220300"),("Chiplun","02355-252333"),
("Dabhol","02358-248722"),("Dapoli","02358-282033"),("Devrukh","02354-260033"),
("Guhagar","02339-240233"),("Jaigad","02357-242233"),("Khed","02356-263333"),
("Lanja","02352-230033"),("Mandangad","02350-225233"),("Nate","02353-225533"),
("Purnagad","02352-237333"),("Rajapur","02353-222033"),("Ratnagiri City","02352-222333"),
("Ratnagiri Rural","02352-230133"),("Sangameshwar","02352-272033"),("Savarde","02355-264033"),
]
def search_ratnagiri_police_stations(query: str = "") -> dict:
    q=query.strip().casefold()
    records=[{"name":n,"district":"Ratnagiri","record_type":"police_station",
              "phone":p,"source_url":SOURCE_URLS[0] if i<10 else SOURCE_URLS[1],
              "verification_status":"district_administration_directory"}
             for i,(n,p) in enumerate(ROWS) if not q or q in n.casefold()]
    return {"district":"Ratnagiri","count":len(records),"records":records,
            "source_urls":SOURCE_URLS,
            "notice":"District administration's published two-page police-station directory. Phone numbers are transcribed as published; confirm before urgent use."}
