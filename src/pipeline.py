
from pathlib import Path
from typing import Any, Dict

from .ocr import extract_text_from_pdf
from .parsers.parser_factory import get_parser
from .mock_generators import ReportMockFactory
from .generation.pdf_renderer import PdfRenderer


def process_pdf(input_pdf: str, output_pdf: str) -> Dict[str, Any]:
    """
    Pipeline מלא:
    PDF -> OCR -> Parser Factory -> Parser ->
    Mock Generator -> PDF Renderer -> PDF סופי.
    """

    input_path = Path(input_pdf)
    output_path = Path(output_pdf)

    # 1. בדיקה שקובץ המקור קיים
    if not input_path.is_file():
        raise FileNotFoundError(
            f"קובץ הקלט לא נמצא: {input_path}"
        )

    # 2. חילוץ הטקסט באמצעות OCR
    raw_text = extract_text_from_pdf(str(input_path))

    print("\n========== טקסט שחולץ מה-PDF ==========")
    print(repr(raw_text[:4000]))
    print("========== סוף הטקסט ==========\n")
    if not raw_text or not raw_text.strip():

        raise RuntimeError(
            "לא הצלחנו לחלץ טקסט מה-PDF. "
            "בדוק את התקנת Tesseract, Poppler ושפת heb."
        )

    # 3. זיהוי סוג הדוח ובחירת Parser
    parser = get_parser(raw_text)

    # 4. פרסור הדוח המקורי
    parsed_report = parser.parse(raw_text)

    if not parsed_report.rows:
        raise ValueError(
            "לא נמצאו שורות נתונים בדוח המקורי. "
            "לא ניתן להמשיך ליצירת דוח סינתטי."
        )

    # 5. קביעת סוג הדוח
    report_type = parsed_report.report_type.upper()

    # תמיכה גם בשמות הישנים וגם בשמות המקוצרים
    if report_type in ("A", "TYPE_A"):
        report_type = "A"
    elif report_type in ("B", "TYPE_B"):
        report_type = "B"
    else:
        raise ValueError(
            f"סוג דוח לא מוכר: {parsed_report.report_type}"
        )

    # 6. בחירת מחולל הנתונים המתאים
    generator = ReportMockFactory.get_generator(report_type)

    # 7. יצירת נתונים סינתטיים חדשים
    synthetic_data = generator.generate(parsed_report)

    # 8. הוספת פרטי עיצוב וסימון ברור שמדובר בהדגמה
    synthetic_data["report_type"] = report_type
    synthetic_data["layout_title"] = (
        "דוח נוכחות סינתטי - סוג A"
        if report_type == "A"
        else "דוח נוכחות סינתטי - סוג B"
    )
    synthetic_data["footer_text"] = (
        "עותק הדגמה בלבד – כל הנתונים במסמך זה סינתטיים "
        "ואינם נתוני המקור."
    )

    # 9. יצירת תיקיית הפלט במידת הצורך
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # 10. המרת הנתונים ל-PDF באמצעות Renderer
    renderer = PdfRenderer()
    renderer.render(synthetic_data, output_path)

    # 11. החזרת פרטי התהליך
    return {
        "input_pdf": str(input_path),
        "output_pdf": str(output_path),
        "detected_type": report_type,
        "parsed_rows": len(parsed_report.rows),
        "synthetic_rows": len(synthetic_data.get("rows", [])),
        "status": "success",
    }
