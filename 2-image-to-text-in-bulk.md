# Image to text in bulk: how image size and confidence change the result

*Written with help from AI. Every number and code example was run and checked on 25 December 2026.*

Tesseract is a free program that reads text in images. It is good at clear, printed text. With many images, the hard part is knowing which results you can trust. Here is what I measured.

## Small images lose words first

I took a [test image](https://raw.githubusercontent.com/tesseract-ocr/test/main/testing/phototest.tif) of 640 x 480 pixels with 60 words, made it smaller, and counted how many words came out right. Then I doubled the size of the small image and tried again.

| Image width | Words right | After doubling the size |
|---|---|---|
| 640 px | 100% | 100% |
| 320 px | 98% | 100% |
| 256 px | 95% | 100% |
| 211 px | 72% | 100% |
| 160 px | 0% | 32% |

Doubling the size takes one line of code and saved the image at 211 pixels. At 160 pixels the letters are gone, and no resizing brings them back. This is one image, so test on your own.

## Turned images fail without an error

Turned 5 degrees, 97% of the words were still right. Turned 90 degrees, 0% were right, and Tesseract still returned text with a confidence of 40. So turn images upright first. Phones often store the direction in the file, and `ImageOps.exif_transpose` in Pillow uses it.

## Use the confidence score to choose what to check

Tesseract gives each word a score from 0 to 100. The average for an image tells you which ones to look at:

| Image | Words right | Average score |
|---|---|---|
| 640 px | 100% | 96 |
| 256 px | 95% | 87 |
| 211 px | 72% | 79 |
| Turned 90 degrees | 0% | 40 |

In this test, 80 was a good limit for sending an image to a person. A high score is not proof, so check important numbers such as totals on receipts.

## The script

[image_text.py](code/image_text.py) fixes the direction, doubles small images and marks the ones to check.

```
pip install pytesseract pillow
python image_text.py receipt1.png receipt2.png
```

You also need [Tesseract](https://github.com/tesseract-ocr/tesseract) itself. Pick the right language with `lang`, for example `deu` for German.

## When a script is not enough

I made a hosted version, [Bulk Image to Text OCR](https://apify.com/rasmus_hovgaard/image-to-text-ocr), for people who have a list of image links and do not want to install anything. It gives one row per image with the text and the score. It costs money per image and is not made for handwriting.
