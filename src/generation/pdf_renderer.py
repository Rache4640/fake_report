# generation/pdf_renderer.py

from pathlib import Path
from typing import Any, Dict
from weasyprint import HTML
from .html_renderer import HtmlRenderer


class PdfRenderer(HtmlRenderer):
    """מחלקה אחראית על המרת נתוני הדו"ח לקובץ PDF סופי מבוסס HTML"""

    def render(self, report_data: Dict[str, Any], output_path: Path) -> None:
        # שימוש במחלקת ה-HtmlRenderer כדי לייצר את המחרוזת המעוצבת
        html_content = self.render_html_string(report_data)

        # יצירת התיקייה במידת הצורך ושמירת ה-PDF
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        HTML(string=html_content).write_pdf(str(output_path))