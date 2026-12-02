"""Sindhudurg Police station directory from the district administration."""
SOURCE_URL = "https://sindhudurg.nic.in/en/police-stations-sindhudurg/"
ROWS = [
("Aachara","Malvan","02365246100","sinps.achara@mahapolice.gov.in"),
("Banda","Sawantwadi","02363270233","sinps.banda@mahapolice.gov.in"),
("Devgad","Devgad","02364261333","sinps.devgad@mahapolice.gov.in"),
("Dodamarg","Dodamarg","02363256650","sinps.dodamarg@mahapolice.gov.in"),
("Kankavali","Kankavali","02367232033","sinps.kankavali@mahapolice.gov.in"),
("Kudal","Kudal","02362222533","sinps.kudal@mahapolice.gov.in"),
("Malvan","Malvan","02365253533","sinps.malvan@mahapolice.gov.in"),
("Nivati","Vengurle","02362228200","sinps.nivati@mahapolice.gov.in"),
("Sawantwadi","Sawantwadi","02363272064","sinps.sawantwaadi@mahapolice.gov.in"),
("Sindhudurgnagari","Kudal","02362228888","sinps.sindhudurgnagri@mahapolice.gov.in"),
("Vaibhavwadi","Vaibhavwadi","0236737133","sinps.vaibhavwadi@mahapolice.gov.in"),
("Vengurle","Vengurle","02366263433","sinps.vengurla@mahapolice.gov.in"),
("Vijaydurg","Devgad","02364245300","sinps.vijaydurg@mahapolice.gov.in"),
]
def search_sindhudurg_police_stations(query: str = "") -> dict:
    q=query.strip().casefold()
    records=[{"name":n,"district":"Sindhudurg","taluka":t,"record_type":"police_station",
              "phone":p,"email":e,"source_url":SOURCE_URL,
              "verification_status":"district_administration_directory"}
             for n,t,p,e in ROWS if not q or q in " ".join((n,t)).casefold()]
    return {"district":"Sindhudurg","count":len(records),"records":records,
            "source_urls":[SOURCE_URL],
            "notice":"District administration directory lists 13 police stations. Taluka and contact fields are reproduced as published."}
