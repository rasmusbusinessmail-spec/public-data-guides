# How to find the scanned pages in a PDF and read only those with OCR

*Written with help from AI. Every number and code example was run and checked on 25 December 2026.*

A PDF page can hold real text, or it can be a picture of text. The usual tools read the first kind at once and return an empty string for the second, without an error. If your files go into a search index or an AI tool, those pages are missing and nobody notices.

## Running OCR on everything is slow

I made a PDF of three pages from a [research paper](https://raw.githubusercontent.com/mozilla/pdf.js/master/web/compressed.tracemonkey-pldi-09.pdf). Two pages had real text and one was a picture of page 3.

| Page | How it was read | Words | Time |
|---|---|---|---|
| 1 | Text in the file | 742 | under 0.1 s |
| 2 | Text in the file | 1,071 | under 0.1 s |
| 3 | OCR at 300 dpi | 855 | 4.1 s |

OCR took more than 40 times as long for one page. It also makes mistakes: 98% of the words it returned were in the real text of that page. So use the text in the file when it is there.

## How to tell the pages apart

A page needs OCR when both are true:

1. The text in the file is shorter than about 20 characters. Scanners often add a page number or a stamp, so do not test for exactly zero.
2. The page has an image. Without this check you run OCR on empty pages.

```python
text = (page.extract_text() or "").strip()
needs_ocr = len(text) < 20 and len(page.images) > 0
```

## The script

[pdf_text.py](code/pdf_text.py) does this page by page and tells you which pages used OCR.

```
pip install pypdf pypdfium2 pytesseract
python pdf_text.py report.pdf
```

You also need [Tesseract](https://github.com/tesseract-ocr/tesseract).

## What this does not catch

Some scanned files already have a bad text layer from an old OCR program. Then the page has text, and the check above says it is fine. Look at a few pages before you trust a large archive.

## Keep the page number

For AI search, store the text page by page and not as one long string. Then an answer can point to page 12, and a person can check it.

## When a script is not enough

I made a hosted version, [PDF to Text with OCR](https://apify.com/rasmus_hovgaard/pdf-to-text-ocr), for lists of PDF links. It uses OCR only where it is needed and lists the page numbers it used it on. It costs money per PDF, and extra per scanned page.
