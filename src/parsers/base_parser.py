from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional
from .text_cleaner import clean_raw_ocr_text
@dataclass(frozen=True)
class AttendanceRow:
    date: str
    day_of_week: str
    entry_time: str
    exit_time: str
    total_hours: str

@dataclass
class ReportSummary:
    total_days: int
    total_hours: float

@dataclass
class AttendanceReport:
    report_type: str
    rows: List[AttendanceRow]
    summary: ReportSummary

class BaseParser(ABC):
    """
    מחלקת בסיס אבסטרקטית המממשת את תבנית העיצוב Template Method
    עבור פרסור דוחות נוכחות מכל הסוגים.
    """
    def __init__(self, report_type: str):
        self.report_type = report_type

    def parse(self, raw_text: str) -> AttendanceReport:
        """
        התהליך המשותף לכלל דוחות הנוכחות: ניקוי טקסט, פיצול לשורות,
        סינון כותרות, פרסור שורות וחילוץ סיכום.
        """
        # שלב 1: ניקוי הטקסט הגולמי באמצעות המודול הייעודי
        cleaned_text = clean_raw_ocr_text(raw_text)
        lines = cleaned_text.splitlines()

        # שלב 2: מעבר על השורות, דילוג על כותרות ופרסור שורות נתונים
        rows = []
        for line in lines:
            if line.strip() and not self._is_header_line(line):
                row = self._parse_row(line)
                if row:
                    rows.append(row)

        # שלב 3: חילוץ סיכום הדו"ח (ממומש על ידי המחלקות היורשות)
        summary = self._parse_summary(lines)

        return AttendanceReport(
            report_type=self.report_type,
            rows=rows,
            summary=summary
        )

    @abstractmethod
    def _is_header_line(self, line: str) -> bool:
        """בדיקה האם השורה היא שורת כותרת שיש לדלג עליה."""
        pass

    @abstractmethod
    def _parse_row(self, line: str) -> Optional[AttendanceRow]:
        """חילוץ שורת נתונים בהתאם למבנה הספציפי של הדו"ח."""
        pass

    @abstractmethod
    def _parse_summary(self, lines: List[str]) -> ReportSummary:
        """חילוץ נתוני הסיכום מתחתית הדו"ח."""
        pass