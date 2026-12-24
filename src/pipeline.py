import logging
from pathlib import Path
from typing import Any, Dict, Optional

from .generation.pdf_renderer import PdfRenderer
from .mock_generators import ReportMockFactory
from .ocr import extract_text_from_pdf
from .parsers.parser_factory import get_parser

logger = logging.getLogger(__name__)

FOOTER_TEXT = (
    "עותק הדגמה בלבד – הנתונים במסמך זה סינתטיים ואינם נתוני המקור."
)


def process_pdf(
    input_pdf: str, output_pdf: str, seed: Optional[int] = None
) -> Dict[str, Any]:
    """PDF סרוק -> OCR -> פרסור -> נתונים סינתטיים -> PDF חדש."""
    input_path = Path(input_pdf)
    output_path = Path(output_pdf)

    if not input_path.is_file():
        raise FileNotFoundError(f"קובץ הקלט לא נמצא: {input_path}")
    if input_path.resolve() == output_path.resolve():
        raise ValueError("קובץ הפלט זהה לקובץ המקור; יש לבחור שם אחר.")

    ocr = extract_text_from_pdf(str(input_path))
    if not ocr.text.strip():
        raise RuntimeError("לא נמצא טקסט ב-PDF. יש לבדוק את איכות הסריקה.")

    report = get_parser(ocr.text).parse(ocr.text, ocr.numeric_text)
    if not report.rows:
        raise ValueError("לא נמצאו שורות נתונים בדוח המקורי.")
    logger.info(
        "זוהה דוח מסוג %s: %d ימי עבודה, %.2f שעות",
        report.report_type, report.summary.total_days, report.summary.total_hours,
    )

    synthetic = ReportMockFactory.get_generator(report.report_type, seed).generate(
        report
    )
    synthetic["layout_title"] = "דוח נוכחות סינתטי"
    synthetic["footer_text"] = FOOTER_TEXT
    PdfRenderer().render(synthetic, output_path)

    return {
        "input_pdf": str(input_path),
        "output_pdf": str(output_path),
        "detected_type": report.report_type,
        "parsed_rows": len(report.rows),
        "synthetic_rows": len(synthetic["rows"]),
        "status": "success",
    }
