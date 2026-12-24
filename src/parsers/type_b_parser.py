from typing import List, Optional

from .base_parser import BaseParser, NUMBER_RE, parse_decimal


class TypeBParser(BaseParser):
    """כרטיס עובד חודשי עם מחיר לשעה וסה"כ לתשלום."""

    def __init__(self):
        super().__init__(report_type="B")

    def _is_hours_label(self, compact_line: str) -> bool:
        return "שעותחודשיות" in compact_line

    def _parse_hourly_rate(self, lines: List[str]) -> Optional[float]:
        for line in lines:
            if "מחירלשעה" in line.replace(" ", ""):
                values = [parse_decimal(token) for token in NUMBER_RE.findall(line)]
                if values:
                    return max(values)
        return None
