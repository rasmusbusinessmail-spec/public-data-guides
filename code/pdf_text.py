"""PDF to text, with OCR only for the pages that need it. pip install pypdf pypdfium2 pytesseract, plus Tesseract."""
import sys

import pypdfium2
import pytesseract
from pypdf import PdfReader


def pages(path, lang="eng", min_chars=20):
    images = pypdfium2.PdfDocument(path)
    for i, page in enumerate(PdfReader(path).pages):
        text = (page.extract_text() or "").strip()
        ocr = len(text) < min_chars and len(page.images) > 0
        if ocr:
            text = pytesseract.image_to_string(images[i].render(scale=300 / 72).to_pil(), lang=lang).strip()
        yield i + 1, ocr, text


if __name__ == "__main__":
    for number, ocr, text in pages(sys.argv[1]):
        print(f"--- page {number}{' (OCR)' if ocr else ''}, {len(text.split())} words")
        print(text[:200])
