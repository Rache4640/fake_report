
from pathlib import Path

from src.pipeline import process_pdf as run_pipeline


def process_pdf(input_pdf, output_pdf=None):
    """
    מקבלת קובץ PDF ומפעילה את כל תהליך העיבוד:
    OCR -> זיהוי סוג דוח -> Parser -> יצירת נתונים סינתטיים
    -> HTML -> PDF.

    מחזירה את הנתיב לקובץ ה-PDF שנוצר.
    """

    input_path = Path(input_pdf)

    if not input_path.is_file():
        raise FileNotFoundError(
            f"קובץ ה-PDF לא נמצא: {input_path}"
        )

    if output_pdf is None:
        output_path = input_path.with_name(
            f"{input_path.stem}_synthetic.pdf"
        )
    else:
        output_path = Path(output_pdf)

    result = run_pipeline(
        input_pdf=str(input_path),
        output_pdf=str(output_path)
    )

    return Path(result["output_pdf"])


if __name__ == "__main__":
    try:
        result = process_pdf(
            r"C:\Users\rache\Downloads\aaaa\n_r_10_n.pdf"       )
        print(f"הקובץ נוצר בהצלחה: {result}")

    except Exception as error:
        print(f"שגיאה: {error}")