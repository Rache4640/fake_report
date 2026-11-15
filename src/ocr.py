
import os
import pymupdf
import pytesseract

from PIL import Image
from io import BytesIO

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)
def extract_text_from_pdf(pdf_path: str) -> str:
    """
    מקבלת נתיב לקובץ PDF סרוק, ממירה את עמודיו לתמונות
    באמצעות PyMuPDF ומחלצת מהן טקסט בעברית באמצעות OCR.
    """

    if not os.path.exists(pdf_path):
        raise FileNotFoundError(
            f"הקובץ לא נמצא בנתיב: {pdf_path}"
        )

    extracted_text = ""

    try:
        # פתיחת קובץ ה-PDF
        document = pymupdf.open(pdf_path)
        # מעבר על כל עמודי המסמך
        for i, page in enumerate(document):

            # המרת העמוד לתמונה באיכות טובה
            pixmap = page.get_pixmap(
                matrix=pymupdf.Matrix(3, 3),
                alpha=False
            )

            # המרת התמונה לפורמט PIL
            image_bytes = pixmap.tobytes("png")
            image = Image.open(BytesIO(image_bytes))

            # הפעלת OCR בעברית
            page_text = pytesseract.image_to_string(
                image,
                lang="heb",
                config="--psm 6"
            )
            extracted_text += (
                f"\n--- עמוד {i + 1} ---\n"
                + page_text
            )

        document.close()

        return extracted_text

    except Exception as e:
        print(f"אירעה שגיאה בתהליך ה-OCR: {e}")
        return ""
