"""Chhatrapati Sambhajinagar City Police published contact directory snapshot.
Source page identifies these as City Police station contacts. Cyber Police is
kept as a separate unit type and not counted as a general police station.
"""
SOURCE_URL = "https://csncity.powercode.in/contact_us"
RECORDS = [
 ("City Chowk Police Station","0240-2240551","9226514024","ps.citychowk.abad@mahapolice.gov.in","police_station"),
 ("Kranti Chowk Police Station","0240-2240552","9226514025","ps.krantichowk.abad@mahapolice.gov.in","police_station"),
 ("Begumpura Police Station","0240-2240562","9226514029","ps.begumpura.abad@mahapolice.gov.in","police_station"),
 ("Vedantnagar Police Station","0240-2351333","9226514031","ps.vedantnagar.abad@mahapolice.gov.in","police_station"),
 ("Chavani Police Station","0240-2240554","9226514026","ps.cantt.abad@mahapolice.gov.in","police_station"),
 ("Daulatabad Police Station","0240-2615651","9226514030","psdaulatabad.abad@mahapolice.gov.in","police_station"),
 ("Waluj Police Station","0240-2240560","9921001474 / 9226514027","ps.waluj.abad@mahapolice.gov.in","police_station"),
 ("MIDC Waluj Police Station","0240-2240552","9226514028","ps.mwaluj.abad@mahapolice.gov.in","police_station"),
 ("Jinsi Police Station","0240-2240555","9226514033","ps.jinsi.abad@mahapolice.gov.in","police_station"),
 ("Cidco Police Station","0240-2240553","9226514032","ps.cidco.abad@mahapolice.gov.in","police_station"),
 ("Mukundwadi Police Station","0240-2240557","9226514036","ps.mwadi.abad@mahapolice.gov.in","police_station"),
 ("MIDC Cidco Police Station","0240-2240558","9881157978","ps.mcidco.abad@mahapolice.gov.in","police_station"),
 ("Harsul Police Station","0240-2981033","9226514039","psharsool.abad@mahapolice.gov.in","police_station"),
 ("Jawaharnagar Police Station","0240-2240556","9226514034","ps.jnagar.abad@mahapolice.gov.in","police_station"),
 ("Osmanpura Police Station","0240-2240561","9226514037","ps.osmanpura.abad@gmail.com","police_station"),
 ("Satara Police Station","0240-2240565","9226514038","ps.satara.abad@mahapolice.gov.in","police_station"),
 ("Pundaliknagar Police Station","0240-2484400","9226514040","pspundlik.abad@mahapolice.gov.in","police_station"),
 ("Cyber Police Station","0240-2326514","9226514017","picybercell.abad@mahapolice.gov.in","cyber_police_station"),
]
def search_chhatrapati_sambhajinagar_city_stations(query: str = "") -> dict:
 q=query.strip().casefold()
 rows=[{"name":n,"district":"Chhatrapati Sambhajinagar City","unit":"City Police",
        "record_type":kind,"phone":phone,"mobile":mobile,"email":email,
        "source_url":SOURCE_URL,"verification_status":"published_city_police_contact_directory"}
       for n,phone,mobile,email,kind in RECORDS if not q or q in n.casefold()]
 return {"district":"Chhatrapati Sambhajinagar City","count":len(rows),"records":rows,
         "general_police_stations":sum(1 for r in rows if r["record_type"]=="police_station"),
         "cyber_police_stations":sum(1 for r in rows if r["record_type"]=="cyber_police_station"),
         "source_urls":[SOURCE_URL],
         "notice":"Published City Police contact-directory snapshot. Contains 17 general station contacts and one separate cyber police station; it is not asserted to be a complete current station census. Contact details should be revalidated with the police unit before operational use."}
