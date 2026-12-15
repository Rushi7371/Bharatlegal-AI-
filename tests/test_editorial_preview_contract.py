"""Contract checks for the primary Editorial Chamber dashboard and connected workspaces.

Run with: python -m unittest discover -s tests -p 'test_*.py'
These checks are intentionally static; they do not claim to test live provider credentials,
authenticated account data, browser rendering, or production deployment.
"""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
DASHBOARD = ROOT / "static" / "editorial-preview" / "index.html"


class EditorialPreviewContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = DASHBOARD.read_text(encoding="utf-8")

    def test_primary_dashboard_and_legacy_fallback_routes_are_wired(self):
        app_source = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertIn('BASE / "static" / "redesign-preview" / "index.html"', app_source)
        self.assertIn('@app.get("/redesign-preview/", include_in_schema=False)', app_source)
        self.assertIn('@app.get("/classic", include_in_schema=False)', app_source)
        self.assertIn('BASE / "static" / "workspace.html"', app_source)
        self.assertIn('@app.get("/legacy", include_in_schema=False)', app_source)
        self.assertIn('href="/classic"', self.html)
        self.assertIn("Live workspace.", self.html)


    def test_dashboard_legacy_workspace_links_do_not_loop_to_new_homepage(self):
        self.assertIn('<a href="/classic"><span class="ico">▦</span> Current workspace</a>', self.html)
        self.assertIn('<a href="/classic">Open current workspace ↗</a>', self.html)
        self.assertNotIn('<a href="/">Open current workspace', self.html)

    def test_mobile_layout_and_keyboard_focus_are_present(self):
        self.assertIn("@media(max-width:720px)", self.html)
        self.assertIn(":focus-visible", self.html)

    def test_english_marathi_and_hindi_dashboard_toggle_are_present(self):
        self.assertIn('id="language-toggle"', self.html)
        self.assertIn('let activeLanguage="en"', self.html)
        self.assertIn("तुमचे कायदेशीर कार्यक्षेत्र", self.html)
        self.assertIn("आपका कानूनी कार्यक्षेत्र", self.html)
        self.assertIn('activeLanguage==="mr"?"hi":"en"', self.html)
        self.assertIn("Live workspace.", self.html)

    def test_dashboard_uses_verified_account_endpoints(self):
        self.assertIn("check('/api/health')", self.html)
        self.assertIn("check('/api/matters')", self.html)
        self.assertIn("check('/api/saved-cases')", self.html)
        self.assertIn("m.data?.matters", self.html)
        self.assertIn("c.data?.cases", self.html)

    def test_ai_status_does_not_claim_live_inference(self):
        self.assertIn("live inference not tested", self.html)
        self.assertIn("Key present", self.html)

    def test_no_browser_embedded_provider_secret(self):
        self.assertNotIn("AIza", self.html)
        self.assertNotIn("sk-", self.html)


    def test_shared_stylesheet_hardens_mobile_controls_and_overflow(self):
        css = (ROOT / "static" / "editorial-preview" / "editorial-chamber.css").read_text(encoding="utf-8")
        self.assertIn("@media (max-width:760px)", css)
        self.assertIn("font-size:16px", css)
        self.assertIn("min-height:44px", css)
        self.assertIn("overflow-x:hidden", css)
        self.assertIn("overflow-wrap:anywhere", css)


    def test_research_workspace_uses_existing_chat_contract(self):
        research = ROOT / "static" / "editorial-preview" / "research-workspace.html"
        html = research.read_text(encoding="utf-8")
        self.assertIn('fetch("/api/chat"', html)
        self.assertIn("practice_area:", html)
        self.assertIn("language:", html)
        self.assertIn("PRIVACY_CONSENT_REQUIRED", html)
        self.assertIn('credentials:"same-origin"', html)
        self.assertIn('answerNode.textContent=data.answer', html)

    def test_dashboard_links_to_research_workspace(self):
        self.assertIn('/editorial-preview/research-workspace.html', self.html)


    def test_scan_workspace_uses_existing_upload_poll_and_export_contracts(self):
        scan = ROOT / "static" / "editorial-preview" / "scan-translate-workspace.html"
        html = scan.read_text(encoding="utf-8")
        self.assertIn('fetch("/api/scan/translate"', html)
        self.assertIn('"/api/scan/jobs/"+encodeURIComponent(jobId)', html)
        self.assertIn('"/api/scan/export/"+kind', html)
        self.assertIn('body.append("file",file)', html)
        self.assertIn('body.append("target_language"', html)
        self.assertIn("PRIVACY", html.upper())
        self.assertIn("15*1024*1024", html)

    def test_dashboard_links_to_scan_workspace(self):
        self.assertIn('/editorial-preview/scan-translate-workspace.html', self.html)


    def test_drafting_workspace_uses_existing_draft_and_export_contracts(self):
        page = ROOT / "static" / "editorial-preview" / "drafting-workspace.html"
        html = page.read_text(encoding="utf-8")
        self.assertIn('fetch("/api/draft"', html)
        self.assertIn("document_type:", html)
        self.assertIn("facts,jurisdiction,tone:", html)
        self.assertIn("facts,", html)
        self.assertIn('"/api/draft/export/"+kind', html)
        self.assertIn("PRIVACY", html.upper())
        self.assertIn("Working draft only", html)

    def test_dashboard_links_to_drafting_workspace(self):
        self.assertIn('/editorial-preview/drafting-workspace.html', self.html)


    def test_ecourts_workspace_uses_verified_case_endpoints(self):
        page = ROOT / "static" / "editorial-preview" / "ecourts-workspace.html"
        html = page.read_text(encoding="utf-8")
        for endpoint in (
            "/api/courts/structure/status",
            "/api/courts/structure/states",
            "/api/courts/structure/districts",
            "/api/courts/structure/complexes",
            "/api/courts/structure/courts",
            "/api/courts/case/",
            "/api/courts/search?",
            "/api/courts/causelist?",
            "/api/saved-cases",
        ):
            self.assertIn(endpoint, html)
        self.assertIn("services.ecourts.gov.in", html)
        self.assertIn("independent third-party provider", html)
        self.assertIn('new URLSearchParams({query:$("sq").value', html)
        self.assertIn('district_code:district', html)
        self.assertIn('complex_code:complex', html)
        self.assertIn("Verify on official eCourts", html)
        self.assertIn("Verify listing and courtroom on official sources", html)

    def test_ecourts_workspace_saves_and_removes_case_references(self):
        page = ROOT / "static" / "editorial-preview" / "ecourts-workspace.html"
        html = page.read_text(encoding="utf-8")
        self.assertIn('method:"PUT"', html)
        self.assertIn('method:"DELETE"', html)
        self.assertIn("deleteSavedCase", html)

    def test_dashboard_links_to_ecourts_workspace(self):
        self.assertIn('/editorial-preview/ecourts-workspace.html', self.html)


    def test_exam_academy_uses_existing_lesson_questions_and_translation_contracts(self):
        page = ROOT / "static" / "editorial-preview" / "exam-academy.html"
        html = page.read_text(encoding="utf-8")
        self.assertIn('"/api/exams/lesson"', html)
        self.assertIn('"/api/exams/questions"', html)
        self.assertIn("guest_consent:true", html)
        self.assertIn("JMFC / Civil Judge", html)
        self.assertIn("AIBE", html)
        self.assertIn("Marathi", html)
        self.assertIn("BNS", html)
        self.assertIn("Score: ", html)
        self.assertIn("q.a", html)
        self.assertIn("q.e", html)
        self.assertIn("Number.isInteger(q.a)", html)
        self.assertIn("q.o.every(option=>typeof option===\"string\"", html)
        self.assertIn("incomplete question, option, answer key or explanation", html)

    def test_dashboard_links_to_exam_academy(self):
        self.assertIn('/editorial-preview/exam-academy.html', self.html)


    def test_matter_document_desk_uses_existing_account_storage_routes(self):
        page = ROOT / "static" / "editorial-preview" / "matter-document-desk.html"
        html = page.read_text(encoding="utf-8")
        self.assertIn('"/api/matters"', html)
        self.assertIn('"/api/documents/"', html)
        self.assertIn('"/documents"', html)
        self.assertIn("cloud matter-storage consent", html)
        self.assertIn("12 MB", html)
        self.assertIn("legal holds can block deletion", html)
        self.assertIn('"matter:"+crypto.randomUUID()', html)
        self.assertIn("application/json", html)

    def test_dashboard_links_to_matter_document_desk(self):
        self.assertIn('/editorial-preview/matter-document-desk.html', self.html)


    def test_fir_register_uses_existing_private_fir_endpoints(self):
        page = ROOT / "static" / "editorial-preview" / "fir-register.html"
        html = page.read_text(encoding="utf-8")
        self.assertIn('"/api/police-fir/records"', html)
        self.assertIn('"/api/police-fir/records/"+encodeURIComponent(id)+"/audit"', html)
        self.assertIn('"/api/police-fir/records/"+encodeURIComponent(r.id)', html)
        self.assertIn("police FIR storage", html)
        self.assertIn("access_basis", html)
        self.assertIn("source_name", html)
        self.assertIn("allegations, not proof of guilt", html)
        self.assertIn("confirm(", html)

    def test_dashboard_links_to_fir_register(self):
        self.assertIn('/editorial-preview/fir-register.html', self.html)


    def test_fir_case_file_uses_existing_attachment_timeline_and_checklist_routes(self):
        page = ROOT / "static" / "editorial-preview" / "fir-register.html"
        html = page.read_text(encoding="utf-8")
        self.assertIn("/documents", html)
        self.assertIn("/timeline", html)
        self.assertIn("/checklist", html)
        self.assertIn("confirmation_note", html)
        self.assertIn("source_document_id", html)
        self.assertIn("user_confirmed", html)
        self.assertIn("not_applicable", html)
        self.assertIn("12 MB", html)
        self.assertIn("Open case file", html)


    def test_fir_workspace_uses_existing_document_analysis_and_saved_brief_contracts(self):
        page = ROOT / "static" / "editorial-preview" / "fir-register.html"
        html = page.read_text(encoding="utf-8")
        self.assertIn('api("/api/analyze"', html)
        self.assertIn('fd.append("save_record_id",activeRecord.id)', html)
        self.assertIn('fd.append("source_document_id",documentId)', html)
        self.assertIn('"/api/police-fir/records/"+encodeURIComponent(activeRecord.id)+"/briefs"', html)
        self.assertIn("saved_to_private_fir", html)
        self.assertIn("extraction_truncated", html)
        self.assertIn("brief-source", html)
        self.assertIn("brief-language", html)
        self.assertIn("AI-processing plus police FIR storage privacy purposes", html)

    def test_client_chamber_uses_real_matter_records_and_labels_fee_estimate(self):
        page = ROOT / "static" / "editorial-preview" / "client-chamber.html"
        html = page.read_text(encoding="utf-8")
        self.assertIn('fetch("/api/matters"', html)
        self.assertIn("makeClients()", html)
        self.assertIn("matter record(s) loaded", html)
        self.assertIn("Indicative fee calculator", html)
        self.assertIn("Not a tax invoice", html)
        self.assertIn("No CRM contacts", html)
        self.assertNotIn("/api/clients", html)
        self.assertNotIn("/api/billing/fee-memo", html)

    def test_dashboard_links_to_client_chamber(self):
        self.assertIn('/editorial-preview/client-chamber.html', self.html)


    def test_all_editorial_pages_declare_mobile_viewports_and_shared_layout(self):
        pages = ("index.html", "research-workspace.html", "scan-translate-workspace.html",
                 "drafting-workspace.html", "ecourts-workspace.html", "exam-academy.html",
                 "matter-document-desk.html", "fir-register.html", "client-chamber.html")
        for name in pages:
            with self.subTest(page=name):
                html = (ROOT / "static" / "editorial-preview" / name).read_text(encoding="utf-8")
                self.assertIn('name="viewport"', html)
                self.assertIn('class="bl-editorial"', html)
                self.assertIn("max-width", html)
        css = (ROOT / "static" / "editorial-preview" / "editorial-chamber.css").read_text(encoding="utf-8")
        self.assertIn("Cross-workspace responsive safeguards", css)
        self.assertIn("grid-template-columns:minmax(0,1fr)!important", css)
        self.assertIn("overflow-x:hidden", css)
        self.assertIn("min-height:44px", css)
        self.assertIn("font-size:16px", css)


    def test_every_workspace_has_consistent_cross_module_navigation(self):
        pages = ("research-workspace.html", "scan-translate-workspace.html",
                 "drafting-workspace.html", "ecourts-workspace.html",
                 "exam-academy.html", "matter-document-desk.html",
                 "fir-register.html", "client-chamber.html")
        targets = ("/editorial-preview/", "/editorial-preview/research-workspace.html",
                   "/editorial-preview/drafting-workspace.html",
                   "/editorial-preview/ecourts-workspace.html",
                   "/editorial-preview/scan-translate-workspace.html",
                   "/editorial-preview/exam-academy.html",
                   "/editorial-preview/matter-document-desk.html",
                   "/editorial-preview/fir-register.html",
                   "/editorial-preview/client-chamber.html", "/privacy")
        for name in pages:
            with self.subTest(page=name):
                html = (ROOT / "static" / "editorial-preview" / name).read_text(encoding="utf-8")
                self.assertIn('aria-label="Workspace navigation"', html)
                for target in targets:
                    self.assertIn('href="' + target + '"', html)

    def test_workspace_privacy_navigation_and_backend_consent_gates_are_real(self):
        app_source = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertIn('@app.get("/privacy")', app_source)
        self.assertIn('BASE / "static" / "privacy.html"', app_source)
        exam = (ROOT / "static" / "editorial-preview" / "exam-academy.html").read_text(encoding="utf-8")
        matters = (ROOT / "static" / "editorial-preview" / "matter-document-desk.html").read_text(encoding="utf-8")
        self.assertIn('href="/privacy"', exam)
        self.assertIn('href="/privacy"', matters)
        self.assertIn('_require_privacy_consent(request, "ai_processing")', app_source)
        self.assertIn('_require_privacy_consent(request, "cloud_matter_storage")', app_source)
        self.assertIn("cloud matter-storage consent enabled", matters)
        self.assertIn("guest_consent:true", exam)

    def test_workspace_status_messages_are_announced_accessibly(self):
        workspace_names = (
            "research-workspace.html",
            "scan-translate-workspace.html",
            "drafting-workspace.html",
            "ecourts-workspace.html",
            "exam-academy.html",
            "matter-document-desk.html",
            "fir-register.html",
            "client-chamber.html",
        )
        for name in workspace_names:
            with self.subTest(workspace=name):
                html = (ROOT / "static" / "editorial-preview" / name).read_text(encoding="utf-8")
                self.assertIn('aria-live="polite"', html)
                self.assertIn('role="status"', html)

    def test_workspace_form_labels_are_explicitly_associated(self):
        import re
        workspace_names = (
            "research-workspace.html", "scan-translate-workspace.html",
            "drafting-workspace.html", "ecourts-workspace.html",
            "exam-academy.html", "matter-document-desk.html",
            "fir-register.html", "client-chamber.html",
        )
        for name in workspace_names:
            with self.subTest(workspace=name):
                html = (ROOT / "static" / "editorial-preview" / name).read_text(encoding="utf-8")
                ids = set(re.findall('id="([^"]+)"', html))
                for target in re.findall('for="([^"]+)"', html):
                    self.assertIn(target, ids, f"{name}: label target #{target} does not exist")

    def test_fir_timeline_extraction_and_confirmation_use_verified_routes(self):
        page = ROOT / "static" / "editorial-preview" / "fir-register.html"
        html = page.read_text(encoding="utf-8")
        self.assertIn('"/timeline/extract"', html)
        self.assertIn('"/confirm"', html)
        self.assertIn("Extract date candidates", html)
        self.assertIn("Verify against source", html)
        self.assertIn("confirmation_note", html)
        self.assertIn("needs_review", html)
        self.assertIn("user_confirmed", html)


    def test_bharatlegal_connect_citizen_workspace_saves_and_lists_private_matters(self):
        page = ROOT / "static" / "redesign-preview" / "index.html"
        html = page.read_text(encoding="utf-8")
        self.assertIn('id="saveClientMatter"', html)
        self.assertIn('id="refreshCitizenMatters"', html)
        self.assertIn("citizenBriefData()", html)
        self.assertIn("type:'citizen_matter_brief'", html)
        self.assertIn("api('/api/matters/'+encodeURIComponent(id)", html)
        self.assertIn("api('/api/matters')", html)
        self.assertIn("filter(m=>m.type==='citizen_matter_brief')", html)
        self.assertIn("cloud matter-storage consent", html)
        self.assertIn("not end-to-end encrypted", html)
        self.assertIn("do not enter highly sensitive, confidential or privileged details", html)
        app_source = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertIn('@app.put("/api/matters/{matter_id}")', app_source)
        self.assertIn('@app.get("/api/matters")', app_source)
        self.assertIn('_require_privacy_consent(request, "cloud_matter_storage")', app_source)

    def test_matter_document_desk_has_live_accessible_search(self):
        page = ROOT / "static" / "editorial-preview" / "matter-document-desk.html"
        html = page.read_text(encoding="utf-8")
        self.assertIn('id="matter-search"', html)
        self.assertIn('type="search"', html)
        self.assertIn('addEventListener("input",renderList)', html)
        self.assertIn("d.client,d.title,d.court,d.case_number,d.status,m.type,m.issue,m.jurisdiction", html)
        self.assertIn("No matters match that search", html)


    def test_primary_workspace_has_account_access_and_matter_crud_controls(self):
        page = ROOT / "static" / "redesign-preview" / "index.html"
        html = page.read_text(encoding="utf-8")
        for marker in (
            'id="authBackdrop"', 'id="loginForm"', "'/api/account/login'",
            "'/api/account/me'", "'/api/account/logout'",
            'id="matterTitle"', 'id="saveMatter"', 'id="matterRows"',
            "'/api/matters/'+encodeURIComponent(id)",
            "data-delete-matter", "'/api/matters/'+encodeURIComponent(id),{method:'DELETE'}",
            "New account registration is temporarily closed",
            'id="bootstrapPanel"', 'id="bootstrapForm"', 'id="bootstrapToken"',
            "'/api/account/bootstrap-status'", "'/api/account/bootstrap'",
            'id="storageText"', 'id="courtText"', 'id="courtConnectivity"',
            'id="bhashiniText"', "'Live inference not tested'", "'/api/system/storage-health'",
            "'/api/courts/data-status'", "'/api/bhashini/status'", "'/api/courts/provider-health'",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, html)
        app_source = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertIn('@app.post("/api/account/login")', app_source)
        self.assertIn('@app.post("/api/account/bootstrap")', app_source)
        self.assertIn('@app.get("/api/account/bootstrap-status")', app_source)
        self.assertIn('BEGIN IMMEDIATE', app_source)
        self.assertIn('bootstrap_admins', app_source)
        self.assertIn('@app.get("/api/account/me")', app_source)
        self.assertIn('@app.put("/api/matters/{matter_id}")', app_source)
        self.assertIn('@app.delete("/api/matters/{matter_id}")', app_source)
        self.assertIn('cloud_matter_storage', app_source)

if __name__ == "__main__":
    unittest.main()
