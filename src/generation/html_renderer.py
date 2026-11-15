# src/generation/html_renderer.py

from typing import Any, Dict
from pathlib import Path
from .base_renderer import BaseRenderer
from .layouts import REPORT_LAYOUTS


class HtmlRenderer(BaseRenderer):
    """מחלקה אחראית על יצירת מחרוזת ה-HTML בעיצוב תעשייתי מדויק ונאמן למקור"""

    def render_html_string(self, report_data: Dict[str, Any]) -> str:
        report_type = report_data.get("report_type", "A").upper()
        layout = REPORT_LAYOUTS.get(report_type, REPORT_LAYOUTS["A"])
        columns = layout["columns"]

        headers_html = "".join(f"<th>{title}</th>" for title, _ in columns)
        rows_html = "".join(
            "<tr>" + "".join(f"<td>{row.get(field, '')}</td>" for _, field in columns) + "</tr>"
            for row in report_data.get("rows", [])
        )

        summary = report_data.get("summary_data", {})
        employee_name = report_data.get("employee_name", "שם עובד פיקטיבי")
        month_year = report_data.get("month_year", "01/2023")
        company_name = report_data.get("company_name", "נ.ע. הנשר כח אדם בע\"מ")

        if report_type == "B":
            # סוג B: טבלת סיכום עליונה הכוללת את שם העובד בתוכה, ופס כותרת שחור מתחתיה
            summary_html = f"""
            <div class="header-summary-container">
                <table class="top-summary-table">
                    <tr>
                        <td class="lbl-cell">שם העובד</td>
                    
                        <td class="val-cell">{employee_name}</td>
                    </tr>
                    <tr>
                        <td class="lbl-cell">סה"כ ימי עבודה לחודש</td>
                    
                        <td class="val-cell">{summary.get('total_days', '')}</td>
                    </tr>
                    <tr>
                        <td class="lbl-cell">סה"כ שעות חודשיות</td>
                    
                        <td class="val-cell">{summary.get('total_hours', '')}</td>
                    </tr>
                    <tr>
                        <td class="lbl-cell">מחיר לשעה</td>
                    
                        <td class="val-cell">{summary.get('hourly_rate', '')}</td>
                    </tr>
                    <tr>
                        <td class="lbl-cell">סה"כ לתשלום</td>
                    
                        <td class="val-cell">{summary.get('total_pay', '')}</td>
                    </tr>
                </table>
                <div class="card-title-bar">
                    <span>כרטיס עובד לחודש: {month_year}</span>
                </div>
            </div>
            """
            top_summary = summary_html
            bottom_summary = ""
            table_class = "main-table-b"
        else:
            # סוג A: כותרת עליונה עם שם החברה ושם העובד, וסיכום בתחתית
            summary_html = f"""
            <div class="bottom-summary-container">
                <table class="bottom-summary-table">
                    <tr><td>{summary.get('total_days', 0)}</td><td>ימים</td></tr>
                    <tr><td>{summary.get('total_hours', 0)}</td><td>סה"כ שעות</td></tr>
                    <tr><td>{summary.get('rate_100', 0)}</td><td>שעות 100%</td></tr>
                    <tr><td>{summary.get('rate_125', 0)}</td><td>שעות 125%</td></tr>
                    <tr><td>{summary.get('rate_150', 0)}</td><td>שעות 150%</td></tr>
                    <tr><td>{summary.get('bonus', 0)}</td><td>בונוס</td></tr>
                    <tr><td>{summary.get('travel', 0)}</td><td>נסיעות</td></tr>
                </table>
            </div>
            """
            top_summary = f"""
            <div class="company-header">
                <span>{company_name}</span>
                <span style="float: left;">שם העובד : {employee_name}</span>
            </div>
            <div style="clear: both; margin-bottom: 10px;"></div>
            """
            bottom_summary = summary_html
            table_class = "main-table-a"

        html_content = f"""
        <!DOCTYPE html>
        <html lang="he" dir="rtl">
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ 
                    font-family: 'David', 'Arial', sans-serif; 
                    direction: rtl; 
                    margin: 20px; 
                    color: #000000; 
                    font-size: 10pt;
                }}
                .company-header {{
                    font-weight: bold;
                    margin-bottom: 5px;
                    font-size: 11pt;
                    width: 85%;
                }}
                .company-header span:last-child {{
                    float: left;
                }}
                .header-summary-container {{
                    margin-bottom: 15px;
                    width: 85%;
                }}
                .top-summary-table {{
                    width: 320px;
                    float: left;
                    border-collapse: collapse;
                    border: 1.5px solid #000;
                }}
                .top-summary-table td {{
                    border: 1px solid #000;
                    padding: 3px 6px;
                    font-size: 9.5pt;
                }}
                .top-summary-table .val-cell {{
                    text-align: left;
                    font-weight: bold;
                }}
                .top-summary-table .lbl-cell {{
                    text-align: right;
                }}
                .card-title-bar {{
                    clear: both;
                    background-color: #222;
                    color: #fff;
                    padding: 5px 10px;
                    font-weight: bold;
                    margin-top: 10px;
                    font-size: 10pt;
                    width: 85%;
                }}

                /* סוג B - טבלה עם מסגרות מלאות */
                table.main-table-b {{ 
                    width: 85%; 
                    border-collapse: collapse; 
                    margin-top: 5px; 
                    margin-bottom: 5px;
                }}
                table.main-table-b th, table.main-table-b td {{ 
                    border: 1px solid #000000; 
                    padding: 3px 5px; 
                    text-align: center; 
                    font-size: 9.5pt;
                }}
                table.main-table-b th {{ 
                    background-color: #dcdcdc; 
                    font-weight: bold; 
                }}

                /* סוג A - טבלה צרה ללא קווים אנכיים, רק קווים אופקיים עדינים */
                table.main-table-a {{ 
                    width: 85%; 
                    border-collapse: collapse; 
                    margin-top: 5px; 
                    margin-bottom: 5px;
                    border-top: 2px solid #000;
                    border-bottom: 2px solid #000;
                }}
                table.main-table-a th {{ 
                    background-color: #dcdcdc; 
                    font-weight: bold; 
                    border-left: none;
                    border-right: none;
                    border-bottom: 2px solid #000;
                    padding: 4px 6px;
                    font-size: 9.5pt;
                }}
                table.main-table-a td {{ 
                    border-left: none;
                    border-right: none;
                    border-top: 1px solid #ccc;
                    border-bottom: 1px solid #ccc;
                    padding: 3px 6px; 
                    text-align: center; 
                    font-size: 9.5pt;
                }}

                .bottom-summary-container {{
                    margin-top: 15px;
                    float: left;
                    width: 250px;
                }}
                .bottom-summary-table {{
                    border-collapse: collapse;
                    border: 1.5px solid #000;
                    width: 100%;
                }}
                .bottom-summary-table td {{
                    border: 1px solid #000;
                    padding: 3px 8px;
                    text-align: center;
                    font-size: 9.5pt;
                }}
                .bottom-summary-table td:first-child {{
                    font-weight: bold;
                    text-align: left;
                    width: 40%;
                }}
                .bottom-summary-table td:last-child {{
                    text-align: right;
                    width: 60%;
                }}
            </style>
        </head>
        <body>
            {top_summary}
            <table class="{table_class}">
                <thead><tr>{headers_html}</tr></thead>
                <tbody>{rows_html}</tbody>
            </table>
            {bottom_summary}
        </body>
        </html>
        """
        return html_content

    def render(self, report_data: Dict[str, Any], output_path: Any) -> None:
        html_content = self.render_html_string(report_data)
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(html_content, encoding="utf-8")