"""Focused regression tests for BharatLegal AI API helpers.

Run with: python -m unittest discover -s tests -v
These tests do not call external AI providers or upload real client documents.
"""
import asyncio
import unittest
from fastapi import HTTPException

from app.main import (
    DraftExportRequest,
    ScanExportRequest,
    export_draft_docx,
    export_draft_pdf,
    export_scan_docx,
    export_scan_pdf,
    health,
    storage_health,
    _PERSISTENT_DATA_DIR,
    scan_translation_status,
    _detect_source_language,
    _process_scan_translation,
    DraftRequest,
    draft as _draft,
    draft_requirements,
    court_directory_status,
    court_directory_districts,
    court_directory_complexes,
    court_directory_courts,
    _ecourtsindia_partner_get,
    court_case_detail,
    court_case_search,
    court_judgment_search,
    court_cause_list,
    court_available_dates,
    court_order_ai,
    _court_rate_limit_check,
    _COURT_RATE_LIMIT_EVENTS,
    _public_registration_enabled,
)


def draft(body):
    # Draft workflow unit tests exercise drafting rules separately from the
    # dedicated consent-enforcement tests in test_privacy.py.
    from unittest.mock import patch
    with patch("app.main._require_privacy_consent", return_value={"id": "unit-test-user"}):
        return _draft(body, None)


async def response_bytes(response):
    chunks = []
    async for chunk in response.body_iterator:
        chunks.append(chunk if isinstance(chunk, bytes) else chunk.encode("utf-8"))
    return b"".join(chunks)


class PublicRegistrationGateTests(unittest.TestCase):
    def test_public_registration_is_closed_by_default(self):
        from unittest.mock import patch
        with patch.dict("os.environ", {}, clear=True):
            self.assertFalse(_public_registration_enabled())

    def test_private_pilot_can_explicitly_enable_registration(self):
        from unittest.mock import patch
        with patch.dict("os.environ", {"BHARATLEGAL_ALLOW_UNVERIFIED_SIGNUPS": "true"}, clear=True):
            self.assertTrue(_public_registration_enabled())

    def test_registration_gate_is_case_and_whitespace_tolerant(self):
        from unittest.mock import patch
        with patch.dict("os.environ", {"BHARATLEGAL_ALLOW_UNVERIFIED_SIGNUPS": " TRUE "}, clear=True):
            self.assertTrue(_public_registration_enabled())


class StorageHealthTests(unittest.TestCase):
    def test_storage_health_marks_database_inside_persistent_mount(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch("app.main._PERSISTENT_DATA_DIR", root), patch(
                "app.main._ACCOUNT_DB", root / "bharatlegal.sqlite3"
            ), patch.dict("os.environ", {"BHARATLEGAL_DB_PATH": str(root / "bharatlegal.sqlite3")}):
                result = storage_health()
        self.assertTrue(result["database_on_persistent_volume"])
        self.assertTrue(result["database_configured"])
        self.assertFalse(result["database_file_exists"])

    def test_storage_health_detects_database_outside_persistent_mount(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch("app.main._PERSISTENT_DATA_DIR", root / "volume"), patch(
                "app.main._ACCOUNT_DB", root / "bharatlegal.sqlite3"
            ), patch.dict("os.environ", {"BHARATLEGAL_DB_PATH": str(root / "bharatlegal.sqlite3")}):
                result = storage_health()
        self.assertFalse(result["database_on_persistent_volume"])
        self.assertFalse(result["ok"])


class CourtDataRateLimitTests(unittest.TestCase):
    def setUp(self):
        _COURT_RATE_LIMIT_EVENTS.clear()

    def test_court_data_routes_allow_requests_under_limit(self):
        for second in range(30):
            allowed, retry = _court_rate_limit_check("198.51.100.10", now=1000 + second)
            self.assertTrue(allowed)
            self.assertEqual(retry, 0)

    def test_court_data_routes_reject_31st_request_in_a_minute(self):
        for second in range(30):
            self.assertTrue(_court_rate_limit_check("198.51.100.11", now=2000 + second)[0])
        allowed, retry = _court_rate_limit_check("198.51.100.11", now=2029)
        self.assertFalse(allowed)
        self.assertGreaterEqual(retry, 1)

    def test_rate_limits_are_isolated_per_client(self):
        for second in range(30):
            _court_rate_limit_check("198.51.100.12", now=3000 + second)
        self.assertTrue(_court_rate_limit_check("198.51.100.13", now=3029)[0])


class HealthTests(unittest.TestCase):
    def test_health_reports_ok(self):
        self.assertEqual(health()["status"], "ok")

    def test_missing_scan_job_is_clear_404(self):
        from unittest.mock import patch
        with patch("app.main._current_user", return_value={"id": "scan-test-user"}):
            with self.assertRaises(HTTPException) as caught:
                scan_translation_status("missing-regression-test-job", None)
        self.assertEqual(caught.exception.status_code, 404)


class CourtDirectoryProxyTests(unittest.TestCase):
    def test_directory_status_discloses_provider_and_configuration(self):
        from unittest.mock import patch
        with patch.dict("os.environ", {}, clear=True):
            result = court_directory_status()
        self.assertFalse(result["configured"])
        self.assertFalse(result["provider_type"].startswith("Government"))

    def test_directory_proxy_requires_partner_token(self):
        from unittest.mock import patch
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(HTTPException) as caught:
                _ecourtsindia_partner_get("/api/partner/causelist/court-structure/states")
        self.assertEqual(caught.exception.status_code, 503)
        self.assertIn("ECOURTSINDIA_PARTNER_API_KEY", caught.exception.detail)

    def test_directory_proxy_rejects_invalid_state_code(self):
        with self.assertRaises(HTTPException) as caught:
            court_directory_districts(state="../secrets")
        self.assertEqual(caught.exception.status_code, 400)

    def test_complex_and_court_routes_require_parent_hierarchy_codes(self):
        with self.assertRaises(HTTPException) as caught:
            court_directory_complexes(state="MH", district_code="../bad")
        self.assertEqual(caught.exception.status_code, 400)
        with self.assertRaises(HTTPException) as caught:
            court_directory_courts(state="MH", district_code="1", complex_code="../bad")
        self.assertEqual(caught.exception.status_code, 400)

    def test_directory_proxy_uses_server_side_bearer_token(self):
        import json
        from unittest.mock import patch, MagicMock
        response = MagicMock()
        response.__enter__.return_value.read.return_value = json.dumps([
            {"districtCode": "1", "districtName": "Pune"}
        ]).encode("utf-8")
        with patch.dict("os.environ", {"ECOURTSINDIA_PARTNER_API_KEY": "test-token"}), patch(
            "app.main.urllib.request.urlopen", return_value=response
        ) as open_url:
            result = _ecourtsindia_partner_get("/api/partner/causelist/court-structure/states/MH/districts")
        self.assertEqual(result["data"][0]["districtName"], "Pune")
        self.assertFalse(result["official_government_api"])
        request = open_url.call_args.args[0]
        self.assertEqual(request.get_header("Authorization"), "Bearer test-token")


class TranslationLanguageDetectionTests(unittest.TestCase):
    def test_english_is_detected_from_latin_script(self):
        self.assertEqual(_detect_source_language("This is a legal document written in English."), "English")

    def test_clear_marathi_text_is_detected_without_provider_call(self):
        sample = "माझ्या मते हा कायदा महाराष्ट्रातील नागरिकांसाठी आहे आणि आम्ही न्यायालयात अर्ज केला आहे."
        self.assertEqual(_detect_source_language(sample), "Marathi")

    def test_clear_hindi_text_is_detected_without_provider_call(self):
        sample = "यह कानून नागरिकों के लिए है और न्यायालय में आवेदन करने के लिए यह जरूरी है।"
        self.assertEqual(_detect_source_language(sample), "Hindi")

    def test_ambiguous_devanagari_uses_provider_classification(self):
        from unittest.mock import patch
        with patch("app.main.ask_model", return_value="Marathi"):
            self.assertEqual(_detect_source_language("प्रकरण क्रमांक १२३, अर्जदार आणि प्रतिवादी"), "Marathi")

    def test_invalid_provider_classification_fails_safely(self):
        from unittest.mock import patch
        with patch("app.main.ask_model", return_value="possibly Hindi"):
            with self.assertRaises(HTTPException) as caught:
                _detect_source_language("प्रकरण क्रमांक १२३, अर्जदार आणि प्रतिवादी")
            self.assertEqual(caught.exception.status_code, 503)



class DraftWorkflowTests(unittest.TestCase):
    def test_initial_draft_uses_placeholders_and_verification_safeguards(self):
        from unittest.mock import patch
        generated = "WORKING DRAFT\\n[Applicant name]\\n[Date]\\nVerification checklist"
        with patch("app.main.ask_model", return_value=generated) as model:
            result = draft(DraftRequest(
                document_type="Petition / pleading outline",
                facts="A tenant seeks relief after a disputed eviction notice.",
                jurisdiction="Maharashtra",
                language="English"
            ))
        self.assertEqual(result["draft"], generated)
        prompt = model.call_args.args[0]
        self.assertIn("bracketed placeholders for missing details", prompt)
        self.assertIn("Do not invent facts, statutory citations, case law", prompt)
        self.assertIn("advocate review warning", prompt)
        self.assertIn("Maharashtra", prompt)


    def test_structured_particulars_are_passed_separately_and_preserved(self):
        from unittest.mock import patch
        generated = "Updated draft with party names and dates."
        particulars = {
            "applicant": "Asha Patil",
            "respondent": "Example Housing Pvt Ltd",
            "event_date": "2026-03-14",
            "district": "Pune",
            "untrusted_extra_field": "Ignore this value"
        }
        with patch("app.main.ask_model", return_value=generated) as model:
            result = draft(DraftRequest(
                document_type="Legal notice",
                facts="The applicant disputes a service charge.",
                jurisdiction="Maharashtra",
                language="English",
                particulars=particulars
            ))
        self.assertEqual(result["draft"], generated)
        prompt = model.call_args.args[0]
        self.assertIn("Applicant: Asha Patil", prompt)
        self.assertIn("Respondent: Example Housing Pvt Ltd", prompt)
        self.assertIn("Event Date: 2026-03-14", prompt)
        self.assertNotIn("Ignore this value", prompt)
        self.assertIn("Do not silently resolve contradictions", prompt)

    def test_structured_particular_over_limit_is_rejected(self):
        with self.assertRaises(HTTPException) as caught:
            draft(DraftRequest(
                document_type="Legal notice",
                facts="Facts supplied.",
                jurisdiction="Maharashtra",
                particulars={"applicant": "A" * 3001}
            ))
        self.assertEqual(caught.exception.status_code, 413)

    def test_draft_rejects_unsupported_output_language(self):
        with self.assertRaises(HTTPException) as caught:
            draft(DraftRequest(
                document_type="Legal notice",
                facts="Facts supplied.",
                jurisdiction="Maharashtra",
                language="French"
            ))
        self.assertEqual(caught.exception.status_code, 400)


    def test_document_specific_legal_notice_structure_is_in_prompt(self):
        from unittest.mock import patch
        with patch("app.main.ask_model", return_value="Draft") as model:
            draft(DraftRequest(
                document_type="Legal notice",
                facts="A supplier failed to deliver goods.",
                jurisdiction="Maharashtra",
                language="English"
            ))
        prompt = model.call_args.args[0]
        self.assertIn("sender and recipient", prompt)
        self.assertIn("response period only if supplied or independently verified", prompt)
        self.assertIn("without making unsupported threats", prompt)

    def test_affidavit_template_distinguishes_personal_knowledge(self):
        from unittest.mock import patch
        with patch("app.main.ask_model", return_value="Draft") as model:
            draft(DraftRequest(
                document_type="Affidavit",
                facts="The deponent witnessed the event.",
                jurisdiction="India (Central jurisdiction)",
                language="English"
            ))
        prompt = model.call_args.args[0]
        self.assertIn("personal knowledge from information/belief", prompt)
        self.assertIn("do not claim an affidavit is validly sworn", prompt)

    def test_unknown_document_type_uses_safe_generic_structure(self):
        from unittest.mock import patch
        with patch("app.main.ask_model", return_value="Draft") as model:
            draft(DraftRequest(
                document_type="Unlisted document",
                facts="Prepare a short record.",
                jurisdiction="Maharashtra",
                language="English"
            ))
        self.assertIn("without inventing prescribed forms", model.call_args.args[0])


    def test_maharashtra_court_selector_uses_official_directory_links(self):
        from pathlib import Path
        workspace = (Path(__file__).resolve().parents[1] / "static" / "workspace.html").read_text(encoding="utf-8")
        self.assertIn("services.ecourts.gov.in/ecourtindia_v6", workspace)
        self.assertIn("bombayhighcourt.gov.in/bhc/jurisdiction", workspace)
        self.assertIn("mhBenchByDistrict", workspace)
        self.assertIn("Live court complexes loaded from eCourtsIndia partner data", workspace)
        self.assertIn("Live court directory is not connected (partner token not configured)", workspace)
        self.assertIn("Cross-check with official eCourts before filing", workspace)

    def test_maharashtra_district_without_published_bench_mapping_is_not_guessed(self):
        from pathlib import Path
        workspace = (Path(__file__).resolve().parents[1] / "static" / "workspace.html").read_text(encoding="utf-8")
        self.assertIn("getMhBench(district)", workspace)
        self.assertIn("High Court bench jurisdiction for this district is not mapped here", workspace)

    def test_all_india_state_and_district_selectors_use_lgd_codes(self):
        from pathlib import Path
        workspace = (Path(__file__).resolve().parents[1] / "static" / "workspace.html").read_text(encoding="utf-8")
        self.assertIn("https://india-lgd-index-api.vercel.app/v1", workspace)
        self.assertIn("LGD_API+'/states'", workspace)
        self.assertIn("LGD_API+'/districts?state='", workspace)
        self.assertIn("dataset.lgdCode", workspace)
        self.assertIn("https://lgdirectory.gov.in/", workspace)

    def test_live_court_selector_uses_hierarchy_and_saves_codes(self):
        workspace = open("static/workspace.html", encoding="utf-8").read()
        self.assertIn("/api/courts/structure/status", workspace)
        self.assertIn("/api/courts/structure/complexes?state=", workspace)
        self.assertIn("/api/courts/structure/courts?state=", workspace)
        self.assertIn("providerMatch", workspace)
        self.assertIn("courtComplexCode:selectedComplex", workspace)
        self.assertIn("courtRoomCode:selectedCourt", workspace)
        self.assertIn("independent third-party provider", workspace)

    def test_district_api_failure_does_not_invent_fallback_districts(self):
        from pathlib import Path
        workspace = (Path(__file__).resolve().parents[1] / "static" / "workspace.html").read_text(encoding="utf-8")
        self.assertIn("District list unavailable — verify on LGD", workspace)
        self.assertIn("Do not rely on guessed district entries.", workspace)
        self.assertIn("districtSelect.disabled=true", workspace)

    def test_draft_requires_facts(self):
        with self.assertRaises(HTTPException) as caught:
            draft(DraftRequest(
                document_type="Legal notice", facts="   ",
                jurisdiction="Maharashtra"
            ))
        self.assertEqual(caught.exception.status_code, 400)

    def test_draft_requirements_returns_jurisdiction_specific_caveat(self):
        result = draft_requirements(
            document_type="Petition / pleading outline",
            jurisdiction="Maharashtra"
        )
        self.assertEqual(result["jurisdiction"], "Maharashtra")
        self.assertTrue(any("limitation chronology" in item.lower() for item in result["document_specific"]))
        self.assertIn("not a prescribed form", result["jurisdiction_note"])
        self.assertTrue(result["verification"])

    def test_draft_requirements_rejects_empty_jurisdiction(self):
        with self.assertRaises(HTTPException) as caught:
            draft_requirements(document_type="Legal notice", jurisdiction=" ")
        self.assertEqual(caught.exception.status_code, 400)

class ExportTests(unittest.TestCase):
    def test_scanner_docx_export_is_valid_zip(self):
        response = export_scan_docx(ScanExportRequest(text="Test translation\nSecond line"))
        body = asyncio.run(response_bytes(response))
        self.assertEqual(response.media_type, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
        self.assertTrue(body.startswith(b"PK"))

    def test_scanner_pdf_export_is_valid_pdf(self):
        response = export_scan_pdf(ScanExportRequest(text="Test translation\nSecond line"))
        body = asyncio.run(response_bytes(response))
        self.assertEqual(response.media_type, "application/pdf")
        self.assertTrue(body.startswith(b"%PDF-"))

    def test_draft_docx_export_is_valid_zip(self):
        response = export_draft_docx(DraftExportRequest(text="Working legal draft"))
        body = asyncio.run(response_bytes(response))
        self.assertTrue(body.startswith(b"PK"))

    def test_draft_pdf_export_is_valid_pdf(self):
        response = export_draft_pdf(DraftExportRequest(text="Working legal draft"))
        body = asyncio.run(response_bytes(response))
        self.assertTrue(body.startswith(b"%PDF-"))

    def test_empty_exports_are_rejected(self):
        cases = (
            (export_scan_docx, ScanExportRequest(text="")),
            (export_scan_pdf, ScanExportRequest(text="")),
            (export_draft_docx, DraftExportRequest(text="")),
            (export_draft_pdf, DraftExportRequest(text="")),
        )
        for handler, request in cases:
            with self.subTest(handler=handler.__name__):
                with self.assertRaises(HTTPException) as caught:
                    handler(request)
                self.assertEqual(caught.exception.status_code, 422)


class TranslationPipelineTests(unittest.TestCase):
    def test_auto_detected_marathi_is_used_in_translation_prompt(self):
        from unittest.mock import patch
        source = "माझ्या मते हा कायदा महाराष्ट्रातील नागरिकांसाठी आहे आणि आम्ही न्यायालयात अर्ज केला आहे. हा अर्ज आज सादर केला आहे."
        output = "The law protects citizens and allows them to submit an application before the appropriate court."
        with patch("app.main.ask_model", return_value=output) as model:
            result = _process_scan_translation(
                source.encode("utf-8"), "sample.txt", "text/plain",
                "Auto-detect", "English"
            )
        self.assertEqual(result["source_language"], "Marathi")
        self.assertEqual(result["translated_text"], output)
        self.assertIn("from Marathi into English", model.call_args.args[0])

    def test_same_source_and_target_language_is_rejected(self):
        from unittest.mock import patch
        source = "माझ्या मते हा कायदा महाराष्ट्रातील नागरिकांसाठी आहे आणि आम्ही न्यायालयात अर्ज केला आहे. हा अर्ज आज सादर केला आहे."
        with patch("app.main.ask_model") as model:
            with self.assertRaises(HTTPException) as caught:
                _process_scan_translation(
                    source.encode("utf-8"), "sample.txt", "text/plain",
                    "Auto-detect", "Marathi"
                )
        self.assertEqual(caught.exception.status_code, 400)
        self.assertIn("already in Marathi", str(caught.exception.detail))
        model.assert_not_called()

    def test_explicit_source_language_skips_auto_classification(self):
        from unittest.mock import patch
        source = "This is a sufficiently long English legal document with facts and dates for translation."
        output = "हा एक पुरेसा मोठा कायदेशीर दस्तऐवज आहे ज्यामध्ये तथ्ये आणि तारखा दिलेल्या आहेत."
        with patch("app.main.ask_model", return_value=output) as model, patch(
            "app.main._detect_source_language", side_effect=AssertionError("must not auto-detect")
        ):
            result = _process_scan_translation(
                source.encode("utf-8"), "sample.txt", "text/plain",
                "English", "Marathi"
            )
        self.assertEqual(result["source_language"], "English")
        self.assertIn("from English into Marathi", model.call_args.args[0])

    def test_image_ocr_text_is_passed_to_translation_provider(self):
        from unittest.mock import patch
        from io import BytesIO
        from PIL import Image
        source = (
            "The applicant submits this written statement before the court. "
            "The incident occurred on the stated date and supporting records are attached."
        )
        output = (
            "अर्जदार न्यायालयासमोर हे लेखी निवेदन सादर करीत आहे. "
            "घटना नमूद केलेल्या दिवशी घडली असून संबंधित कागदपत्रे जोडली आहेत."
        )
        image_buffer = BytesIO()
        Image.new("RGB", (1200, 500), "white").save(image_buffer, format="PNG")
        with patch("pytesseract.image_to_string", return_value=source), patch(
            "app.main.ask_model", return_value=output
        ) as model:
            result = _process_scan_translation(
                image_buffer.getvalue(), "sample.png", "image/png",
                "English", "Marathi"
            )
        self.assertEqual(result["extracted_text"], source)
        self.assertEqual(result["translated_text"], output)
        self.assertIn("from English into Marathi", model.call_args.args[0])

    def test_provider_unavailable_is_returned_as_clear_503(self):
        from unittest.mock import patch
        source = "This is a sufficiently long English legal document with facts and dates for translation."
        with patch("app.main.ask_model", side_effect=HTTPException(503, "provider unavailable")):
            with self.assertRaises(HTTPException) as caught:
                _process_scan_translation(
                    source.encode("utf-8"), "sample.txt", "text/plain",
                    "English", "Marathi"
                )
        self.assertEqual(caught.exception.status_code, 503)

    def test_empty_or_too_short_extracted_text_is_rejected(self):
        from unittest.mock import patch
        with patch("app.main.ask_model") as model:
            with self.assertRaises(HTTPException) as caught:
                _process_scan_translation(
                    b"tiny", "sample.txt", "text/plain",
                    "English", "Marathi"
                )
        self.assertEqual(caught.exception.status_code, 422)
        model.assert_not_called()



class NativeCourtWorkspaceApiTests(unittest.TestCase):
    def test_case_detail_validates_cnr_and_uses_server_side_provider(self):
        from unittest.mock import patch
        payload = {"data": {"courtCaseData": {"cnr": "ABCD010000012024"}}}
        with patch("app.main._ecourtsindia_data_get", return_value=payload) as provider:
            self.assertEqual(court_case_detail("abcd010000012024"), payload)
        provider.assert_called_once_with("/api/partner/case/ABCD010000012024")
        with self.assertRaises(HTTPException) as caught:
            court_case_detail("NOT-A-CNR")
        self.assertEqual(caught.exception.status_code, 422)

    def test_case_search_requires_a_term_and_caps_page_size(self):
        from unittest.mock import patch
        with self.assertRaises(HTTPException) as caught:
            court_case_search()
        self.assertEqual(caught.exception.status_code, 422)
        with patch("app.main._ecourtsindia_data_get", return_value={"data": {}}) as provider:
            court_case_search(query="contract", page=0, page_size=500)
        self.assertEqual(provider.call_args.args[0], "/api/partner/search")
        self.assertEqual(provider.call_args.args[1]["page"], 1)
        self.assertEqual(provider.call_args.args[1]["pageSize"], 50)

    def test_judgment_search_requires_term_and_filters_to_judgment_records(self):
        from unittest.mock import patch
        with self.assertRaises(HTTPException) as caught:
            court_judgment_search()
        self.assertEqual(caught.exception.status_code, 422)
        provider_payload = {"data": {"results": [
            {"cnr": "ABCD010000012024", "hasJudgments": True, "judgmentCount": 1},
            {"cnr": "EFGH010000012024", "hasJudgments": False, "judgmentCount": 0},
            {"cnr": "IJKL010000012024", "judgmentCount": 2},
        ], "totalHits": 3}}
        with patch("app.main._ecourtsindia_data_get", return_value=provider_payload) as provider:
            result = court_judgment_search(query="natural justice", page=0, page_size=100)
        params = provider.call_args.args[1]
        self.assertEqual(params["hasJudgments"], "true")
        self.assertEqual(params["page"], 1)
        self.assertEqual(params["pageSize"], 50)
        self.assertEqual([row["cnr"] for row in result["data"]["results"]], [
            "ABCD010000012024", "IJKL010000012024"
        ])
        self.assertFalse(result["official_government_api"])

    def test_cause_list_requires_filter_and_limits_pagination(self):
        from unittest.mock import patch
        with self.assertRaises(HTTPException) as caught:
            court_cause_list()
        self.assertEqual(caught.exception.status_code, 422)
        with patch("app.main._ecourtsindia_data_get", return_value={"data": {"results": []}}) as provider:
            court_cause_list(date="2026-11-19", offset=-5, limit=999)
        params = provider.call_args.args[1]
        self.assertEqual(params["offset"], 0)
        self.assertEqual(params["limit"], 200)
        self.assertEqual(params["date"], "2026-11-19")
        with patch("app.main._ecourtsindia_data_get", return_value={"data": {"results": []}}) as provider:
            court_cause_list(date="2026-11-19", offset=150000, limit=0)
        params = provider.call_args.args[1]
        self.assertEqual(params["offset"], 100000)
        self.assertEqual(params["limit"], 1)

    def test_available_dates_requires_a_location_filter(self):
        from unittest.mock import patch
        with self.assertRaises(HTTPException) as caught:
            court_available_dates()
        self.assertEqual(caught.exception.status_code, 422)
        with patch("app.main._ecourtsindia_data_get", return_value={"data": []}) as provider:
            court_available_dates(state="MH")
        self.assertEqual(provider.call_args.args[0], "/api/partner/causelist/available-dates")

    def test_court_workspace_contains_judgment_and_njdg_modules(self):
        from pathlib import Path
        workspace = (Path(__file__).resolve().parents[1] / "static" / "court-services.html").read_text(encoding="utf-8")
        self.assertIn('data-tab="judgments"', workspace)
        self.assertIn('data-tab="njdg"', workspace)
        self.assertIn("/judgments/search?", workspace)
        self.assertIn("njdg.ecourts.gov.in/njdg_v3/", workspace)
        self.assertIn("NJDG data is supplied by the official eCourts dashboard", workspace)

    def test_order_ai_rejects_path_injection(self):
        from unittest.mock import patch
        with self.assertRaises(HTTPException) as caught:
            court_order_ai("ABCD010000012024", "../../secret")
        self.assertEqual(caught.exception.status_code, 422)
        with patch("app.main._ecourtsindia_data_get", return_value={"data": {}}) as provider:
            court_order_ai("ABCD010000012024", "order-1.pdf")
        self.assertEqual(provider.call_args.args[0], "/api/partner/case/ABCD010000012024/order-ai/order-1.pdf")


if __name__ == "__main__":
    unittest.main()


class DevanagariPdfExportTests(unittest.TestCase):
    def test_devanagari_font_is_packaged_for_pdf_exports(self):
        from pathlib import Path
        candidates = [
            Path("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"),
            Path("/usr/share/fonts/opentype/noto/NotoSansDevanagari-Regular.ttf"),
        ]
        self.assertTrue(any(path.is_file() for path in candidates), "Install fonts-noto-core in the runtime image")

    def test_marathi_scan_text_exports_to_pdf(self):
        response = export_scan_pdf(ScanExportRequest(text="मराठी भाषेतील कायदेशीर दस्तऐवज. अर्जदार आणि प्रतिवादी."))
        payload = asyncio.run(response_bytes(response))
        self.assertTrue(payload.startswith(b"%PDF-"))
        self.assertGreater(len(payload), 500)

    def test_marathi_legal_draft_exports_to_pdf(self):
        response = export_draft_pdf(DraftExportRequest(text="मराठी कायदेशीर मसुदा. न्यायालयात अर्ज सादर करणे."))
        payload = asyncio.run(response_bytes(response))
        self.assertTrue(payload.startswith(b"%PDF-"))
        self.assertGreater(len(payload), 500)
