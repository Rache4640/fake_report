from html import escape
from pathlib import Path
from typing import Any, Dict

from .base_renderer import BaseRenderer
from .layouts import REPORT_LAYOUTS

STYLES = """
@page { size: A4; margin: 14mm 14mm 16mm;
        @bottom-center { content: element(footer); } }
* { box-sizing: border-box; }
body { margin: 0; direction: rtl; color: #1c2733; font-size: 9.5pt;
       font-family: Arial, 'Noto Sans Hebrew', 'DejaVu Sans', sans-serif; }
.footer { position: running(footer); text-align: center; font-size: 8pt;
          color: #8a1f1f; }
.title { margin: 0 0 3mm; font-size: 14pt; font-weight: bold; }
.details { width: 100%; margin-bottom: 4mm; border-collapse: collapse; }
.details td { padding: 0; font-weight: bold; }
.details td:last-child { text-align: left; }
.main { width: 100%; border-collapse: collapse; }
.main th { background: #24415f; color: #fff; padding: 1.6mm 1mm;
           text-align: center; }
.main td { padding: 1.15mm 1mm; text-align: center; white-space: nowrap;
           border-bottom: 0.3pt solid #b9c2cc; }
.main tr { page-break-inside: avoid; }
.main .shabbat td { background: #e3e7ec; }
.main .totals td { font-weight: bold; border-top: 1.2pt solid #24415f;
                   border-bottom: 1.2pt solid #24415f; }
.type-b .main th, .type-b .main td { border: 0.5pt solid #7d8894; }
.type-b .main td { height: 6mm; }
.summary { width: 75mm; margin: 5mm 0; border-collapse: collapse;
           page-break-inside: avoid; }
.type-b .summary { margin-top: 0; }
.summary td { border: 0.5pt solid #7d8894; padding: 1.1mm 2.5mm; }
.summary td:last-child { width: 28mm; font-weight: bold; text-align: center; }
"""


def _text(value: Any) -> str:
    return escape(str(value if value is not None else ""))


class HtmlRenderer(BaseRenderer):
    """בונה את דף ה-HTML של הדוח לפי הפריסה של הסוג שלו."""

    def render_html_string(self, report_data: Dict[str, Any]) -> str:
        report_type = str(report_data.get("report_type", "")).upper()
        if report_type not in REPORT_LAYOUTS:
            raise ValueError(f"אין פריסה לסוג דוח: {report_type!r}")

        layout = REPORT_LAYOUTS[report_type]
        summary = self._summary_table(layout, report_data["summary_data"])
        table = self._main_table(layout, report_data)
        body = summary + table if report_type == "B" else table + summary

        if report_type == "B":
            context = f"כרטיס עובד לחודש: {report_data.get('month_year', '')}"
        else:
            context = report_data.get("company_name", "")

        return f"""<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="UTF-8">
<title>{_text(report_data.get("layout_title", "דוח נוכחות"))}</title>
<style>{STYLES}</style>
</head>
<body class="type-{report_type.lower()}">
<div class="footer">{_text(report_data.get("footer_text", ""))}</div>
<h1 class="title">{_text(report_data.get("layout_title", "דוח נוכחות"))}</h1>
<table class="details"><tr>
<td>{_text(context)}</td>
<td>שם העובד: {_text(report_data.get("employee_name", ""))}</td>
</tr></table>
{body}
</body>
</html>"""

    @staticmethod
    def _main_table(layout: Dict[str, Any], report_data: Dict[str, Any]) -> str:
        columns = layout["columns"]
        header = "".join(f"<th>{_text(title)}</th>" for title, _ in columns)

        rows = []
        for row in report_data["rows"]:
            css = ' class="shabbat"' if row.get("is_shabbat") else ""
            cells = "".join(f"<td>{_text(row.get(name))}</td>" for _, name in columns)
            rows.append(f"<tr{css}>{cells}</tr>")

        if layout["totals"]:
            summary = report_data["summary_data"]
            cells = "".join(
                f"<td>{_text(summary.get(layout['totals'].get(name)))}</td>"
                for _, name in columns
            )
            rows.append(f'<tr class="totals">{cells}</tr>')

        return (
            f'<table class="main"><thead><tr>{header}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table>'
        )

    @staticmethod
    def _summary_table(layout: Dict[str, Any], summary: Dict[str, Any]) -> str:
        rows = "".join(
            f"<tr><td>{_text(label)}</td><td>{_text(summary.get(name))}</td></tr>"
            for label, name in layout["summary"]
        )
        return f'<table class="summary">{rows}</table>'

    def render(self, report_data: Dict[str, Any], output_path: Any) -> None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(self.render_html_string(report_data), encoding="utf-8")
