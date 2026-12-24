"""חילוץ טקסט מדוחות PDF סרוקים באמצעות Tesseract."""

import os
import shutil
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
import pymupdf
import pytesseract
from PIL import Image

WINDOWS_TESSERACT = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
ZOOM = 4  # 72dpi * 4 = 288dpi


@dataclass(frozen=True)
class OcrResult:
    """
    text - זיהוי בעברית: כותרות, תוויות ומקומות עבודה.
    numeric_text - זיהוי במצב אנגלית: תאריכים, שעות וסכומים. מודל העברית
    משמיט תאריכים בטבלאות, ולכן המספרים נקראים בנפרד.
    """

    text: str
    numeric_text: str


def _configure_tesseract() -> None:
    command = (
        os.environ.get("TESSERACT_CMD")
        or shutil.which("tesseract")
        or WINDOWS_TESSERACT
    )
    if not (Path(command).is_file() or shutil.which(command)):
        raise RuntimeError(
            "Tesseract לא נמצא. יש להתקין אותו או להגדיר את נתיבו "
            "במשתנה הסביבה TESSERACT_CMD."
        )
    pytesseract.pytesseract.tesseract_cmd = command


def _page_to_gray(page) -> np.ndarray:
    pixmap = page.get_pixmap(
        matrix=pymupdf.Matrix(ZOOM, ZOOM), colorspace=pymupdf.csGRAY, alpha=False
    )
    pixels = np.frombuffer(pixmap.samples, np.uint8)
    return pixels.reshape(pixmap.height, pixmap.stride)[:, : pixmap.width].copy()


def _remove_table_lines(gray: np.ndarray) -> np.ndarray:
    """מוחק קווי טבלה, שאחרת נקראים כתווים ומשבשים את הספרות."""
    _, ink = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
    length = 25 * ZOOM
    vertical = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((length, 1), np.uint8))
    horizontal = cv2.morphologyEx(
        ink, cv2.MORPH_OPEN, np.ones((1, length * 2), np.uint8)
    )
    lines = cv2.dilate(vertical | horizontal, np.ones((3, 3), np.uint8))
    result = gray.copy()
    result[lines > 0] = 255
    return result


def _recognize(image: Image.Image, lang: str) -> str:
    return pytesseract.image_to_string(image, lang=lang, config="--psm 6")


def extract_text_from_pdf(pdf_path: str) -> OcrResult:
    """מחלצת מכל עמודי ה-PDF טקסט עברי וטקסט מספרי."""
    if not Path(pdf_path).is_file():
        raise FileNotFoundError(f"הקובץ לא נמצא בנתיב: {pdf_path}")

    _configure_tesseract()

    with pymupdf.open(pdf_path) as document:
        images = [
            Image.fromarray(_remove_table_lines(_page_to_gray(page)))
            for page in document
        ]

    # כל קריאה מריצה תהליך Tesseract נפרד, ולכן אפשר לבצע שתיים במקביל
    with ThreadPoolExecutor(max_workers=2) as pool:
        hebrew = [pool.submit(_recognize, image, "heb") for image in images]
        numeric = [pool.submit(_recognize, image, "eng") for image in images]
        return OcrResult(
            text="\n".join(job.result() for job in hebrew),
            numeric_text="\n".join(job.result() for job in numeric),
        )
