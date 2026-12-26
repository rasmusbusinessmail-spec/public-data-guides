"""Text and a confidence score for many images. pip install pytesseract pillow, plus Tesseract."""
import sys

import pytesseract
from PIL import Image, ImageOps


def read(path, lang="eng"):
    image = ImageOps.exif_transpose(Image.open(path)).convert("L")
    if image.width < 1000:
        image = image.resize((image.width * 2, image.height * 2), Image.LANCZOS)
    d = pytesseract.image_to_data(image, lang=lang, output_type=pytesseract.Output.DICT)
    words = [(w, float(c)) for w, c in zip(d["text"], d["conf"]) if w.strip() and float(c) >= 0]
    confidence = sum(c for _, c in words) / len(words) if words else 0
    return " ".join(w for w, _ in words), round(confidence, 1)


if __name__ == "__main__":
    for path in sys.argv[1:]:
        text, confidence = read(path)
        print(path, confidence, "CHECK BY HAND" if confidence < 80 else "ok", text[:80], sep=" | ")
