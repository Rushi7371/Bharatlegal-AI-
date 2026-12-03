"""Mumbai City Police station-in-charge contact snapshot.

Transcribed from Mumbai Police's public Police Station Incharge pages.
Only stations visible in the inspected page snapshots are included; the
organisational structure page reports 93 police stations, so this module is
explicitly partial. Cyber regional units are separate record types.
"""
SOURCE_URLS = [
 "https://mumbaipolice.gov.in/Police_incharge?page=1",
 "https://mumbaipolice.gov.in/Police_incharge?page=3",
 "https://mumbaipolice.gov.in/Organisational",
]
# name, office phone, mobile, email, record type
RECORDS = [
 ("Aarey","29272485","8976952425","ps.aareysub.mum@mahapolice.gov.in","police_station"),
 ("Malabar Hill","23635517, 23635513","8108544699","ps.malabarhill.mum@mahapolice.gov.in","police_station"),
 ("N. M. Joshi Marg","02223085732","8976947224","ps.nmjoshimarg.mum@mahapolice.gov.in","police_station"),
 ("Shivaji Nagar","25500402, 25500506","8976947962","ps.shivajinagar.mum@mahapolice.gov.in","police_station"),
 ("Agripada","23070532","8976947220","ps.agripada.mum@mahapolice.gov.in","police_station"),
 ("L. T. Marg","22080303, 22069230","8976947208","ps.ltmarg.mum@mahapolice.gov.in","police_station"),
 ("Airport","26156309, 26156921","8976951977","ps.airport.mum@mahapolice.gov.in","police_station"),
 ("South Regional Cyber","23801069, 23801070","8976952608","ps.southcyber.mum@mahapolice.gov.in","cyber_police_unit"),
 ("Amboli","26762001, 26762002","8976952042","ps.amboli.mum@mahapolice.gov.in","police_station"),
 ("Central Regional Cyber","02235673226","8976952609","ps.centralcyber.mum@mahapolice.gov.in","cyber_police_unit"),
 ("Andheri","26831562","8976952149","ps.andheri.mum@mahapolice.gov.in","police_station"),
 ("East Regional Cyber","20857044","8976952610","ps.eastcyber.mum@mahapolice.gov.in","cyber_police_unit"),
 ("Antop Hill","24071784, 24074447","8976947231","ps.antophill.mum@mahapolice.gov.in","police_station"),
 ("West Regional Cyber","26504008","8976952611","cyberpst-mum@mahapolice.gov.in","cyber_police_unit"),
 ("Azad Maidan","22620697, 22678115","8976947178","ps.azadmaidan.mum@mahapolice.gov.in","police_station"),
 ("North Regional Cyber","02220891877","8976952612","ps.northcyber.mum@mahapolice.gov.in","cyber_police_unit"),
 ("BKC","26504481, 26504482","8976951976","ps.bkc.mum@mahapolice.gov.in","police_station"),
 ("Bandra","26423122","8976951979","ps.bandra.mum@mahapolice.gov.in","police_station"),
 ("Bangur Nagar","28769390, 28769391","8976952152","ps.bangurnagar.mum@mahapolice.gov.in","police_station"),
 ("Dharavi","24073988, 24074368","8976947950","ps.dharavi.mum@mahapolice.gov.in","police_station"),
 ("Bhandup","25952171, 25961971","8976947968","ps.bhandup.mum@mahapolice.gov.in","police_station"),
 ("Juhu","26184432, 26183856","8976951982","ps.juhu.mum@mahapolice.gov.in","police_station"),
 ("Kalachowki","23757357","8976947226","ps.kalachowki.mum@mahapolice.gov.in","police_station"),
 ("Kandivali","28056603","8976952417","ps.kandivali.mum@mahapolice.gov.in","police_station"),
 ("Kanjurmarg","25782636, 25782637","8976947969","ps.kanjurmarg.mum@mahapolice.gov.in","police_station"),
 ("Kasturba Marg","28066158, 28654014","8976952430","ps.kasturba.mum@mahapolice.gov.in","police_station"),
 ("Khar","26498645, 26496030","8976951980","ps.khar.mum@mahapolice.gov.in","police_station"),
 ("Kherwadi","26570877","8976947974","ps.kherwadi.mum@mahapolice.gov.in","police_station"),
 ("Kurar","28402911","8976952427","ps.kurar.mum@mahapolice.gov.in","police_station"),
 ("Kurla","26509024, 26500478","8976947237","ps.kurla.mum@mahapolice.gov.in","police_station"),
 ("MHB Colony","28677402, 28679323","8976952420","ps.mhb.mum@mahapolice.gov.in","police_station"),
 ("MIDC","28394205, 28368352","8976952150","ps.midc.mum@mahapolice.gov.in","police_station"),
 ("M. R. A. Marg","22620759","8976947179","ps.mra.mum@mahapolice.gov.in","police_station"),
 ("Mahim","24456237, 24453833","8976947235","ps.mahim.mum@mahapolice.gov.in","police_station"),
 ("Malad","28821147","8976952415","ps.malad.mum@mahapolice.gov.in","police_station"),
 ("Malvani","28827557","8976952416","ps.malvani.mum@mahapolice.gov.in","police_station"),
 ("Mankhurd","25554511","8976947960","ps.mankhurd.mum@mahapolice.gov.in","police_station"),
 ("Marine Drive","22880265","8976947165","ps.marinedrive.mum@mahapolice.gov.in","police_station"),
 ("Meghwadi","28210860, 28210819","8976952043","ps.meghwadi.mum@mahapolice.gov.in","police_station"),
 ("Matunga","24014732","8976947227","ps.matunga.mum@mahapolice.gov.in","police_station"),
 ("Mulund","25684535","8976947970","ps.mulund.mum@mahapolice.gov.in","police_station"),
 ("Mumbai Sagari-1","24440396","8976947214","ps.mumbaisagari.mum@mahapolice.gov.in","police_station"),
]
def search_mumbai_city_police_stations(query: str = "") -> dict:
 q=query.strip().casefold()
 rows=[{"name":name,"district":"Mumbai City","unit":"Mumbai Police",
        "record_type":kind,"phone":phone,"mobile":mobile,"email":email,
        "source_url":SOURCE_URLS[0] if i<21 else SOURCE_URLS[1],
        "verification_status":"published_mumbai_police_station_incharge_snapshot"}
       for i,(name,phone,mobile,email,kind) in enumerate(RECORDS)
       if not q or q in name.casefold()]
 general=sum(1 for r in rows if r["record_type"]=="police_station")
 cyber=len(rows)-general
 return {"district":"Mumbai City","count":len(rows),"records":rows,
         "general_police_stations":general,"cyber_police_units":cyber,
         "official_organisational_structure_station_count":93,
         "source_urls":SOURCE_URLS,
         "notice":"Partial source snapshot: 42 entries are transcribed from two inspected Police Station Incharge pages, including 37 general stations and five regional cyber units. Mumbai Police's organisational structure page reports 93 police stations, so this is not a complete directory. Contacts and incumbents may change; verify with Mumbai Police before operational use."}
