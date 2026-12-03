import sys
import types
import unittest
from unittest.mock import patch

from app.document_ocr import _bounded_page_indexes, ocr_pdf_pages


class DocumentOCRTests(unittest.TestCase):
    def test_empty_page_list_does_not_start_ocr(self):
        result = ocr_pdf_pages(b"", [])
        self.assertEqual(result["pages"], {})
        self.assertFalse(result["metadata"]["attempted"])

    def test_page_selection_is_bounded_and_reports_omitted_pages(self):
        selected, skipped = _bounded_page_indexes(range(25))
        self.assertEqual(selected, list(range(20)))
        self.assertEqual(skipped, 5)

    def test_only_supported_languages_are_accepted(self):
        with self.assertRaisesRegex(ValueError, "eng, hin and mar"):
            ocr_pdf_pages(b"x", [0], languages="eng+tam")

    def test_ocr_returns_page_indexed_text_and_language_metadata(self):
        class FakePixmap:
            def tobytes(self, _format):
                return b"png-bytes"

        class FakePage:
            rect = types.SimpleNamespace(width=612, height=792)

            def get_pixmap(self, **_kwargs):
                return FakePixmap()

        class FakeDocument:
            page_count = 1

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def load_page(self, _index):
                return FakePage()

        fake_fitz = types.SimpleNamespace(
            open=lambda **_kwargs: FakeDocument(),
            Matrix=lambda *_args: object(),
        )
        fake_pytesseract = types.SimpleNamespace(
            get_languages=lambda **_kwargs: ["eng", "hin", "mar"],
            image_to_string=lambda *_args, **_kwargs: "Recognised legal text",
        )
        fake_pil_image = types.SimpleNamespace(open=lambda _stream: object())
        fake_pil = types.ModuleType("PIL")
        fake_pil.Image = fake_pil_image
        with (
            patch("app.document_ocr.shutil.which", return_value="/usr/bin/tesseract"),
            patch.dict(
                sys.modules,
                {"fitz": fake_fitz, "pytesseract": fake_pytesseract, "PIL": fake_pil},
            ),
        ):
            result = ocr_pdf_pages(b"pdf", [0], languages="eng+hin+mar")
        self.assertEqual(result["pages"], {0: "Recognised legal text"})
        self.assertEqual(result["metadata"]["pages_processed"], 1)
        self.assertEqual(result["metadata"]["languages"], ["eng", "hin", "mar"])
        self.assertEqual(result["metadata"]["pages_skipped"], 0)

    def test_missing_language_pack_fails_closed(self):
        fake_pytesseract = types.SimpleNamespace(get_languages=lambda **_kwargs: ["eng"])
        with (
            patch("app.document_ocr.shutil.which", return_value="/usr/bin/tesseract"),
            patch.dict(
                sys.modules,
                {
                    "fitz": types.SimpleNamespace(),
                    "pytesseract": fake_pytesseract,
                    "PIL": types.SimpleNamespace(Image=types.SimpleNamespace()),
                },
            ),
        ):
            with self.assertRaisesRegex(RuntimeError, "language data is missing"):
                ocr_pdf_pages(b"pdf", [0], languages="eng+mar")


if __name__ == "__main__":
    unittest.main()
