"""Regression coverage for in-app document analysis extraction and page provenance."""
import asyncio
import io
import sys
import types
import unittest
from unittest.mock import patch
from starlette.datastructures import UploadFile
from fastapi import HTTPException

from app.main import analyze


class FakeRequest:
    pass


class DocumentAnalysisTests(unittest.TestCase):
    def test_text_file_is_analyzed_without_ocr(self):
        upload = UploadFile(filename="notice.txt", file=io.BytesIO(b"Notice dated 1 December 2026"))
        with patch("app.main._require_privacy_consent", return_value={"id": "test"}), patch(
            "app.main.ask_model", return_value={"answer": "summary"}
        ) as model:
            result = asyncio.run(analyze(FakeRequest(), upload, question="Summarise this document.", language="English"))
        self.assertEqual(result["filename"], "notice.txt")
        self.assertEqual(result["ocr"]["attempted"], False)
        self.assertIn("Notice dated 1 December 2026", model.call_args.args[0])
        self.assertIn("Parties and roles", model.call_args.args[0])
        self.assertIn("Obligations, rights and requested relief", model.call_args.args[0])
        self.assertIn("Legal references", model.call_args.args[0])
        self.assertIn("Not stated", model.call_args.args[0])

    def test_text_pdf_is_extracted_without_invoking_ocr(self):
        class Page:
            def extract_text(self):
                return "Court: Civil Judge Senior Division"

        class Reader:
            def __init__(self, _stream):
                self.pages = [Page()]

        upload = UploadFile(filename="order.pdf", file=io.BytesIO(b"pdf bytes"))
        with patch.dict(sys.modules, {"pypdf": types.SimpleNamespace(PdfReader=Reader)}), patch(
            "app.document_ocr.ocr_pdf_pages"
        ) as ocr, patch("app.main._require_privacy_consent", return_value={"id": "test"}), patch(
            "app.main.ask_model", return_value={"answer": "summary"}
        ) as model:
            result = asyncio.run(analyze(FakeRequest(), upload, question="Summarise this document.", language="English"))
        ocr.assert_not_called()
        self.assertFalse(result["ocr"]["attempted"])
        self.assertEqual(result["source_page_count"], 1)
        self.assertIn("[PDF page 1]", model.call_args.args[0])
        self.assertIn("Civil Judge Senior Division", model.call_args.args[0])

    def test_docx_paragraphs_keep_paragraph_provenance(self):
        class Paragraph:
            def __init__(self, text):
                self.text = text

        class Document:
            def __init__(self, _stream):
                self.paragraphs = [Paragraph("Agreement dated 2 December 2026"), Paragraph("Payment due in 30 days")]

        upload = UploadFile(filename="agreement.docx", file=io.BytesIO(b"docx bytes"))
        with patch.dict(sys.modules, {"docx": types.SimpleNamespace(Document=Document)}), patch(
            "app.main._require_privacy_consent", return_value={"id": "test"}
        ), patch("app.main.ask_model", return_value={"answer": "summary"}) as model:
            result = asyncio.run(analyze(FakeRequest(), upload, question="Summarise this document.", language="English"))
        prompt = model.call_args.args[0]
        self.assertIn("[DOCX paragraph 1]", prompt)
        self.assertIn("[DOCX paragraph 2]", prompt)
        self.assertEqual(result["ocr"]["attempted"], False)
        self.assertIsNone(result["source_page_count"])

    def test_scanned_pdf_ocr_text_keeps_original_page_number_and_skip_metadata(self):
        class Page:
            def __init__(self, value):
                self.value = value

            def extract_text(self):
                return self.value

        class Reader:
            def __init__(self, _stream):
                self.pages = [Page("Selectable page one"), Page(""), Page("")]

        fake_pypdf = types.SimpleNamespace(PdfReader=Reader)
        ocr_result = {
            "pages": {1: "OCR page two"},
            "metadata": {
                "attempted": True, "pages_processed": 1, "pages_skipped": 1,
                "languages": ["eng", "hin", "mar"]
            }
        }
        upload = UploadFile(filename="petition.pdf", file=io.BytesIO(b"pdf bytes"))
        with patch.dict(sys.modules, {"pypdf": fake_pypdf}), patch(
            "app.document_ocr.ocr_pdf_pages", return_value=ocr_result
        ), patch("app.main._require_privacy_consent", return_value={"id": "test"}), patch(
            "app.main.ask_model", return_value={"answer": "summary"}
        ) as model:
            result = asyncio.run(analyze(FakeRequest(), upload, question="Summarise this document.", language="English"))
        prompt = model.call_args.args[0]
        self.assertIn("[PDF page 1]", prompt)
        self.assertIn("[PDF page 2 - OCR]", prompt)
        self.assertIn("OCR page two", prompt)
        self.assertEqual(result["source_page_count"], 3)
        self.assertEqual(result["pages_extracted"], 3)
        self.assertEqual(result["pages_omitted"], 0)
        self.assertEqual(result["ocr"]["pages_skipped"], 1)

    def test_scanned_pdf_only_ocr_processes_first_twenty_missing_pages(self):
        class Page:
            def extract_text(self):
                return ""

        class Reader:
            def __init__(self, _stream):
                self.pages = [Page() for _ in range(22)]

        ocr_pages = {index: f"Recognised page {index + 1}" for index in range(20)}
        ocr_result = {
            "pages": ocr_pages,
            "metadata": {
                "attempted": True, "pages_processed": 20, "pages_skipped": 2,
                "languages": ["eng", "hin", "mar"]
            }
        }
        upload = UploadFile(filename="scanned.pdf", file=io.BytesIO(b"pdf bytes"))
        with patch.dict(sys.modules, {"pypdf": types.SimpleNamespace(PdfReader=Reader)}), patch(
            "app.document_ocr.ocr_pdf_pages", return_value=ocr_result
        ) as ocr, patch("app.main._require_privacy_consent", return_value={"id": "test"}), patch(
            "app.main.ask_model", return_value={"answer": "summary"}
        ) as model:
            result = asyncio.run(analyze(FakeRequest(), upload, question="Summarise this document.", language="English"))
        self.assertEqual(ocr.call_args.args[1], list(range(22)))
        prompt = model.call_args.args[0]
        self.assertIn("[PDF page 20 - OCR]", prompt)
        self.assertIn("[PDF page 21]\n[No selectable text on this page]", prompt)
        self.assertIn("[PDF page 22]\n[No selectable text on this page]", prompt)
        self.assertEqual(result["ocr"]["pages_processed"], 20)
        self.assertEqual(result["ocr"]["pages_skipped"], 2)

    def test_pdf_text_extraction_is_capped_and_omitted_pages_are_reported(self):
        class Page:
            def extract_text(self):
                return "Page content"

        class Reader:
            def __init__(self, _stream):
                self.pages = [Page() for _ in range(205)]

        upload = UploadFile(filename="large-page-count.pdf", file=io.BytesIO(b"pdf bytes"))
        with patch.dict(sys.modules, {"pypdf": types.SimpleNamespace(PdfReader=Reader)}), patch(
            "app.main._require_privacy_consent", return_value={"id": "test"}
        ), patch("app.main.ask_model", return_value={"answer": "summary"}) as model:
            result = asyncio.run(analyze(FakeRequest(), upload, question="Summarise this document.", language="English"))
        prompt = model.call_args.args[0]
        self.assertEqual(result["source_page_count"], 205)
        self.assertEqual(result["pages_extracted"], 200)
        self.assertEqual(result["pages_omitted"], 5)
        self.assertIn("[PDF page 200]", prompt)
        self.assertNotIn("[PDF page 201]", prompt)

    def test_ai_processing_consent_is_checked_before_file_read_or_model_call(self):
        upload = UploadFile(filename="notice.txt", file=io.BytesIO(b"private text"))
        with patch("app.main._require_privacy_consent", side_effect=HTTPException(403, "Consent required")), patch(
            "app.main.ask_model"
        ) as model:
            with self.assertRaises(HTTPException) as caught:
                asyncio.run(analyze(FakeRequest(), upload, question="Summarise this document.", language="English"))
        self.assertEqual(caught.exception.status_code, 403)
        self.assertEqual(upload.file.tell(), 0)
        model.assert_not_called()

    def test_analysis_question_and_language_are_validated_before_file_read(self):
        cases = [
            ({"question": "x" * 2001}, 413),
            ({"language": "Klingon"}, 400),
        ]
        for kwargs, expected_status in cases:
            upload = UploadFile(filename="notice.txt", file=io.BytesIO(b"private text"))
            with self.subTest(kwargs=kwargs), patch(
                "app.main._require_privacy_consent", return_value={"id": "test"}
            ), patch("app.main.ask_model") as model:
                with self.assertRaises(HTTPException) as caught:
                    asyncio.run(analyze(FakeRequest(), upload, **({"question": "Summarise this document.", "language": "English"} | kwargs)))
            self.assertEqual(caught.exception.status_code, expected_status)
            self.assertEqual(upload.file.tell(), 0)
            model.assert_not_called()

    def test_oversized_document_is_rejected_before_ai_analysis(self):
        upload = UploadFile(filename="large.txt", file=io.BytesIO(b"x" * (12 * 1024 * 1024 + 1)))
        with patch("app.main._require_privacy_consent", return_value={"id": "test"}), patch(
            "app.main.ask_model"
        ) as model:
            with self.assertRaises(HTTPException) as caught:
                asyncio.run(analyze(FakeRequest(), upload, question="Summarise this document.", language="English"))
        self.assertEqual(caught.exception.status_code, 413)
        self.assertEqual(upload.file.tell(), 12 * 1024 * 1024 + 1)
        model.assert_not_called()

    def test_analysis_ui_displays_ocr_coverage_and_truncation_warnings(self):
        from pathlib import Path
        html = (Path(__file__).resolve().parents[1] / "static" / "index.html").read_text()
        self.assertIn("OCR pages processed:", html)
        self.assertIn("OCR pages skipped:", html)
        self.assertIn("PDF pages omitted:", html)
        self.assertIn("PDF page extraction was capped at 200 pages", html)
        self.assertIn("analysis covers only the beginning of the document", html)
        self.assertIn("Review the original document before relying on this analysis", html)

    def test_unsupported_file_extension_is_rejected(self):
        upload = UploadFile(filename="evidence.exe", file=io.BytesIO(b"data"))
        with patch("app.main._require_privacy_consent", return_value={"id": "test"}):
            with self.assertRaises(HTTPException) as caught:
                asyncio.run(analyze(FakeRequest(), upload, question="Summarise this document.", language="English"))
        self.assertEqual(caught.exception.status_code, 415)


if __name__ == "__main__":
    unittest.main()
