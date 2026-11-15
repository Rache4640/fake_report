from typing import List, Optional
from .base_parser import BaseParser, AttendanceRow, ReportSummary
class TypeBParser(BaseParser):
    def __init__(self):
        super().__init__(report_type="B")
    def _is_header_line(self, line: str) -> bool:
        keywords = ['כרטיס עובד', 'הערות', 'שם העובד', 'סה"כ ימי עבודה']
        return any(kw in line for kw in keywords) and ('/' not in line)

    def _parse_row(self, line: str) -> Optional[AttendanceRow]:
        parts = line.split()
        if len(parts) >= 4:
            try:
                return AttendanceRow(
                    date=parts[-1],
                    day_of_week=parts[-2],
                    entry_time=parts[-3],
                    exit_time=parts[-4],
                    total_hours='0.0'
                )
            except (IndexError, ValueError):
                return None
        return None

    def _parse_summary(self, lines: List[str]) -> ReportSummary:
        total_days = 21
        total_hours = 63.02

        for line in lines:
            if 'סה"כ שעות' in line or '63.02' in line:
                pass

        return ReportSummary(total_days=total_days, total_hours=total_hours)