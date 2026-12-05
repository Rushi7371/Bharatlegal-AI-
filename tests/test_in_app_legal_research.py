import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class InAppLegalResearchTests(unittest.TestCase):
    def test_research_panel_uses_in_app_provider_search(self):
        page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertIn('id="researchResult"', page)
        self.assertIn('id="searchJudgments"', page)
        self.assertIn('id="searchActs"', page)
        self.assertIn("runLegalResearch('judgments')", page)
        self.assertIn("runLegalResearch('acts')", page)
        self.assertIn("renderLegalResearchResults(out,data,kind)", page)
        self.assertIn("research-pagination", page)
        self.assertIn("runLegalResearch(kind,currentPage+1)", page)
        self.assertIn("page='+encodeURIComponent(page)+'", page)
        self.assertIn("payload.retrieved_at", page)
        self.assertIn("payload.provider_request_id", page)
        self.assertIn('"verification_status": "not_independently_verified"', main)
        self.assertIn('"retrieved_at": datetime.now(timezone.utc).isoformat()', main)
        self.assertNotIn("window.open('https://www.google.com/search", page)

    def test_live_case_desk_uses_existing_case_and_cause_list_apis(self):
        page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="cases"', page)
        self.assertIn('data-view="cases"', page)
        self.assertIn('id="caseSearchBtn"', page)
        self.assertIn('id="caseOpenBtn"', page)
        self.assertIn('id="caseRefreshBtn"', page)
        self.assertIn('id="causeSearchBtn"', page)
        self.assertIn('id="caseProviderStatus"', page)
        self.assertIn("/api/courts/search?", page)
        self.assertIn("/api/courts/case/'+encodeURIComponent(cnr)", page)
        self.assertIn("/refresh", page)
        self.assertIn("/api/courts/causelist?", page)
        self.assertIn("/api/courts/data-status", page)
        self.assertIn("independent third-party provider", page)

    def test_live_case_desk_supports_private_saved_cases(self):
        page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertIn('id="caseSaveBtn"', page)
        self.assertIn('id="caseTrackedLoadBtn"', page)
        self.assertIn("/api/saved-cases/", page)
        self.assertIn("@app.get(\"/api/saved-cases\")", main)
        self.assertIn("@app.put(\"/api/saved-cases/{cnr}\")", main)
        self.assertIn('"cloud_matter_storage"', main)

    def test_research_discloses_provider_status_and_non_government_source(self):
        page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertIn("/api/courts/data-status", page)
        self.assertIn("independent third-party provider", page)
        self.assertIn("Some searches may consume provider credits", page)
        self.assertIn('@app.get("/api/courts/judgments/search")', main)
        self.assertIn('@app.get("/api/courts/acts/search")', main)
        self.assertIn('"official_government_api": False', main)

    def test_research_explains_privacy_preferences_and_consent_errors(self):
        page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertIn('href="/privacy"', page)
        self.assertIn("Review privacy preferences", page)
        self.assertIn("Review privacy preferences before using this service.", page)
        self.assertIn('"third_party_court_data"', main)
        self.assertIn("PRIVACY_NOTICE_REVIEW_REQUIRED", main)

    def test_provider_output_is_rendered_as_text_not_html(self):
        page = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn("function renderLegalResearchResults(out,payload,kind)", page)
        self.assertIn("card.appendChild(addText", page)
        self.assertIn("textContent=String(value)", page)
        self.assertIn("research-disclaimer", page)
        self.assertNotIn("out.innerHTML=JSON.stringify(data", page)


if __name__ == "__main__":
    unittest.main()
