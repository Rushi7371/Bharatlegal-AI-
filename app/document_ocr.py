"""Bounded OCR for image-only PDF pages.

The Docker runtime installs Tesseract plus English, Hindi and Marathi language data.
OCR is optional at runtime and fails with an actionable error if those binaries or
language packs are unavailable. Only explicitly selected pages are rasterised.
"""
from __future__ import annotations

import io
import shutil
from typing import Iterable

MAX_OCR_PAGES = 20
OCR_DPI = 150
MAX_RENDER_PIXELS = 4_000_000
SUPPORTED_LANGUAGES = {"eng", "hin", "mar"}


def _bounded_page_indexes(page_indexes: Iterable[int]) -> tuple[list[int], int]:
    """Return at most MAX_OCR_PAGES unique indexes and the number omitted."""
    indexes = list(dict.fromkeys(int(index) for index in page_indexes))
    return indexes[:MAX_OCR_PAGES], max(0, len(indexes) - MAX_OCR_PAGES)


def ocr_pdf_pages(
    pdf_bytes: bytes,
    page_indexes: Iterable[int],
    *,
    languages: str = "eng+hin+mar",
) -> dict:
    """OCR selected zero-based PDF pages and return page text plus safe metadata."""
    indexes, pages_skipped = _bounded_page_indexes(page_indexes)
    if not indexes:
        return {"pages": {}, "metadata": {
            "attempted": False, "pages_processed": 0, "pages_skipped": 0, "languages": []
        }}
    requested = [part.strip() for part in languages.split("+") if part.strip()]
    if not requested or any(part not in SUPPORTED_LANGUAGES for part in requested):
        raise ValueError("OCR languages must be selected from eng, hin and mar.")
    if not shutil.which("tesseract"):
        raise RuntimeError("OCR engine is not installed in this runtime.")
    try:
        import fitz
        import pytesseract
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError("OCR dependencies are not installed in this runtime.") from exc

    try:
        installed = set(pytesseract.get_languages(config=""))
    except Exception as exc:
        raise RuntimeError("Tesseract could not be started; OCR is unavailable.") from exc
    missing = [language for language in requested if language not in installed]
    if missing:
        raise RuntimeError(
            "OCR language data is missing: " + ", ".join(missing) +
            ". Install the matching Tesseract language packs before enabling this language."
        )

    result = {}
    with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
        for index in indexes:
            if index < 0 or index >= document.page_count:
                raise ValueError("OCR page index is outside the uploaded PDF.")
            page = document.load_page(index)
            rect = page.rect
            estimated_pixels = (rect.width * OCR_DPI / 72) * (rect.height * OCR_DPI / 72)
            scale = min(1.0, (MAX_RENDER_PIXELS / estimated_pixels) ** 0.5)
            matrix_scale = (OCR_DPI / 72) * scale
            pixmap = page.get_pixmap(
                matrix=fitz.Matrix(matrix_scale, matrix_scale), alpha=False
            )
            image = Image.open(io.BytesIO(pixmap.tobytes("png")))
            try:
                result[index] = pytesseract.image_to_string(
                    image, lang="+".join(requested), config="--psm 3"
                ).strip()
            except Exception as exc:
                raise RuntimeError(f"OCR failed on PDF page {index + 1}.") from exc
    return {
        "pages": result,
        "metadata": {
            "attempted": True,
            "pages_processed": len(result),
            "pages_skipped": pages_skipped,
            "languages": requested,
            "dpi": OCR_DPI,
        },
    }
