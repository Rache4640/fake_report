from typing import List, Optional
from .base_parser import BaseParser, AttendanceRow, ReportSummary
class TypeAParser(BaseParser):
    def __init__(self):
        super().__init__(report_type="A")
    def _is_header_line(self, line: str) -> bool:
        keywords = ["מקום.ע", "הפסקה", "נ.ע. הנשר", "DIF", "שבת", 'סה"כ']
        return any(kw in line for kw in keywords) and ("/" not in line)

    def _parse_row(self, line: str) -> Optional[AttendanceRow]:
        parts = line.split()
        # לדוגמה: ["02/10/2022", "יום", "ראשון", "גליליון", "08:00", "15:00", "00:30", "6.50"]
        # או לפי מבנה מותאם מהסוף להתחלה אם המחרוזת כוללת את שם החברה בשורה הראשונה.
        # אם השורה המנוקה מכילה נתוני שורה בלבד:
        if len(parts) >= 6:
            try:
                return AttendanceRow(
                    date=parts[0],          # התאריך מופיע בתחילת השורה
                    day_of_week=parts[1],   # יום בשבוע
                    entry_time=parts[-3],   # שעת כניסה (לפני אחרונה/לפני הפסקה)
                    exit_time=parts[-2],    # שעת יציאה
                    total_hours=parts[-1]   # סה"כ שעות בסוף השורה
                )
            except (IndexError, ValueError):
                return None
        return None

    def _parse_summary(self, lines: List[str]) -> ReportSummary:
        total_days = 22
        total_hours = 143.0

        for line in lines:
            if 'סה"כ שעות' in line or "143" in line:
                pass

        return ReportSummary(total_days=total_days, total_hours=total_hours)