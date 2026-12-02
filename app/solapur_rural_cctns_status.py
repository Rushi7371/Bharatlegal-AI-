"""Solapur Rural CCTNS publication and official contact metadata.
This deliberately does not expose live FIR data or imply API access.
"""
SOURCE_URL = "https://www.solapurpolice.gov.in/special-unit/67ed04ea60d36add1b6d07ed"
HOME_URL = "https://solapurpolice.gov.in/en"
def get_solapur_rural_cctns_status() -> dict:
    return {
      "district":"Solapur Rural",
      "official_district_station_count":25,
      "control_room":"02172732000",
      "police_helpline":"112",
      "cyber_crime_helpline":"1930",
      "sp_email":"sp.solapur.r@mahapolice.gov.in",
      "cctns_implementation_reported":True,
      "station_level_fir_database_updates_reported":True,
      "public_api_access_confirmed":False,
      "bharatlegal_live_fir_connection":False,
      "source_urls":[SOURCE_URL,HOME_URL],
      "notice":"Official Solapur Rural Police describes CCTNS as implemented and says station-level FIR-related databases are updated online. This is not evidence of a public API or permission for BharatLegal AI to access live case records."
    }
