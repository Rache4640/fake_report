import logging
import re
from abc import ABC, abstractmethod
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, timedelta
from itertools import product
from typing import List, Optional, Tuple

from .text_cleaner import clean_raw_ocr_text

logger = logging.getLogger(__name__)

DATE_FORMAT = "%d/%m/%Y"
HEBREW_DAYS = ["שני", "שלישי", "רביעי", "חמישי", "שישי", "שבת", "ראשון"]

DATE_RE = re.compile(r"(?<!\d)(\d{1,2})/(\d{1,2})/(\d{4}|\d{2})(?!\d)")
TIME_RE = re.compile(r"(?<!\d)([01]?\d|2[0-3]):([0-5]\d)(?!\d)")
NUMBER_RE = re.compile(r"(?<![\d.,])\d+(?:,\d{3})*(?:\.\d+)?")

# ספרות ש-Tesseract מחליף ביניהן בסריקות
_CONFUSABLE = {"1": "47", "4": "1", "7": "1", "3": "8", "8": "36", "6": "8"}
_HOURS_TOLERANCE = 0.011


@dataclass(frozen=True)
class AttendanceRow:
    date: str
    day_of_week: str
    entry_time: str
    exit_time: str
    total_hours: str
    break_time: str = "00:00"
    location: str = ""
    is_holiday: bool = False


@dataclass
class ReportSummary:
    total_days: int
    total_hours: float
    hourly_rate: Optional[float] = None


@dataclass
class AttendanceReport:
    report_type: str
    rows: List[AttendanceRow]
    summary: ReportSummary
    company_name: str = ""


@dataclass
class RawRow:
    """שורה כפי שנקראה, לפני תיקון. times ו-numbers בסדר: כניסה, יציאה..."""

    date: Optional[date]
    times: List[str] = field(default_factory=list)
    numbers: List[float] = field(default_factory=list)


def to_minutes(value: str) -> int:
    hours, minutes = value.split(":")
    return int(hours) * 60 + int(minutes)


def to_time(minutes: int) -> str:
    minutes %= 24 * 60
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def parse_decimal(token: str) -> float:
    """ממיר מספר; נקודה עשרונית שאבדה בסריקה משוחזרת (650 -> 6.50)."""
    token = token.replace(",", "")
    if "." not in token and len(token) >= 3:
        return int(token) / 100
    return float(token)


def worked_minutes(entry: str, exit_: str, break_time: str = "00:00") -> int:
    """דקות עבודה נטו; יציאה שמוקדמת מהכניסה היא אחרי חצות."""
    duration = (to_minutes(exit_) - to_minutes(entry)) % (24 * 60)
    return duration - to_minutes(break_time)


def worked_hours(entry: str, exit_: str, break_time: str = "00:00") -> float:
    return round(worked_minutes(entry, exit_, break_time) / 60, 2)


def _time_variants(value: str) -> List[Tuple[int, str]]:
    """כל הקריאות האפשריות של שעה, עם מספר הספרות שהוחלפו בכל אחת."""
    options = [char + _CONFUSABLE.get(char, "") for char in value]
    variants = []
    for chars in product(*options):
        candidate = "".join(chars)
        if TIME_RE.fullmatch(candidate):
            changes = sum(a != b for a, b in zip(candidate, value))
            variants.append((changes, candidate))
    return variants


def reconcile_times(
    entry: str, exit_: str, break_time: str, total: Optional[float]
) -> Optional[Tuple[str, str]]:
    """
    מתקן שעות לפי עמודת הסה"כ. מחזיר None אם אין תיקון יחיד שמתאים לסה"כ,
    כדי לא לנחש.
    """
    if total is None:
        return entry, exit_

    matches = [
        (entry_changes + exit_changes, new_entry, new_exit)
        for entry_changes, new_entry in _time_variants(entry)
        for exit_changes, new_exit in _time_variants(exit_)
        if abs(worked_hours(new_entry, new_exit, break_time) - total)
        <= _HOURS_TOLERANCE
    ]
    if not matches:
        return None
    fewest = min(match[0] for match in matches)
    best = [match[1:] for match in matches if match[0] == fewest]
    return best[0] if len(best) == 1 else None


class BaseParser(ABC):
    """תהליך הפרסור המשותף (Template Method) לכל סוגי הדוחות."""

    # מספר עמודות השעה בשורת עבודה: כניסה, יציאה ואולי הפסקה
    time_columns = 2

    def __init__(self, report_type: str):
        self.report_type = report_type

    def parse(
        self, raw_text: str, numeric_text: Optional[str] = None
    ) -> AttendanceReport:
        """numeric_text הוא פלט הזיהוי המספרי; בלעדיו הכול נקרא מ-raw_text."""
        lines = clean_raw_ocr_text(raw_text).splitlines()
        numeric_lines = (
            lines
            if numeric_text is None
            else clean_raw_ocr_text(numeric_text).splitlines()
        )

        raw_rows = [row for row in map(self._read_row, numeric_lines) if row]
        self._repair_dates(raw_rows)

        rows = []
        for raw in raw_rows:
            if len(raw.times) < 2:
                continue  # יום ללא עבודה
            if raw.date is None:
                logger.warning("שורה עם שעות הושמטה: התאריך לא נקרא.")
                continue
            rows.append(self._build_row(raw))

        rows = self._add_text_fields(rows, lines)
        # הסכימה בדקות, כדי שעיגול של כל שורה לא יצטבר בסה"כ
        minutes = sum(
            worked_minutes(row.entry_time, row.exit_time, row.break_time)
            for row in rows
        )
        summary = ReportSummary(
            total_days=len(rows),
            total_hours=round(minutes / 60, 2),
            hourly_rate=self._parse_hourly_rate(lines),
        )
        self._check_stated_hours(summary, lines)
        return AttendanceReport(
            report_type=self.report_type,
            rows=rows,
            summary=summary,
            company_name=self._parse_company_name(lines),
        )

    def _read_row(self, line: str) -> Optional[RawRow]:
        date_match = DATE_RE.search(line)
        time_matches = list(TIME_RE.finditer(line))
        if not date_match and len(time_matches) < 2:
            return None

        times = [match.group() for match in time_matches][: self.time_columns]
        if not time_matches:
            return RawRow(self._to_date(date_match))

        # בזיהוי האנגלי השורה נקראת משמאל לימין: סה"כ, יציאה, כניסה, תאריך
        if date_match:
            is_reversed = date_match.start() > time_matches[0].start()
        else:
            before = line[: time_matches[0].start()]
            is_reversed = bool(NUMBER_RE.search(before))

        if is_reversed:
            times.reverse()
            number_area = line[: time_matches[0].start()]
        else:
            number_area = line[time_matches[-1].end():]
        numbers = [parse_decimal(token) for token in NUMBER_RE.findall(number_area)]
        if is_reversed:
            numbers.reverse()

        return RawRow(self._to_date(date_match), times, numbers)

    @staticmethod
    def _to_date(match) -> Optional[date]:
        if match is None:
            return None
        day, month, year = (int(part) for part in match.groups())
        try:
            return date(year + 2000 if year < 100 else year, month, day)
        except ValueError:
            return None

    @staticmethod
    def _repair_dates(rows: List[RawRow]) -> None:
        """דוח הוא חודשי: מיישר חודש חריג, ומשלים תאריך יחיד שחסר ברצף."""
        months = Counter((r.date.year, r.date.month) for r in rows if r.date)
        if not months:
            return
        year, month = months.most_common(1)[0][0]
        for row in rows:
            if row.date and (row.date.year, row.date.month) != (year, month):
                try:
                    row.date = row.date.replace(year=year, month=month)
                except ValueError:
                    row.date = None

        for previous, row, following in zip(rows, rows[1:], rows[2:]):
            if row.date is None and previous.date and following.date:
                if following.date - previous.date == timedelta(days=2):
                    row.date = previous.date + timedelta(days=1)

    def _build_row(self, raw: RawRow) -> AttendanceRow:
        entry, exit_ = raw.times[:2]
        break_time = raw.times[2] if len(raw.times) > 2 else "00:00"
        total = raw.numbers[0] if raw.numbers else None
        day = raw.date.strftime(DATE_FORMAT)

        fixed = reconcile_times(entry, exit_, break_time, total)
        if fixed is None:
            logger.warning('%s: השעות אינן תואמות לסה"כ; יש לבדוק את המקור.', day)
        else:
            entry, exit_ = fixed

        return AttendanceRow(
            date=day,
            day_of_week=HEBREW_DAYS[raw.date.weekday()],
            entry_time=to_time(to_minutes(entry)),
            exit_time=to_time(to_minutes(exit_)),
            total_hours=f"{worked_hours(entry, exit_, break_time):.2f}",
            break_time=break_time,
            is_holiday=self._is_holiday(raw),
        )

    @abstractmethod
    def _is_hours_label(self, compact_line: str) -> bool:
        """האם השורה (ללא רווחים) היא שורת סה"כ השעות החודשי."""

    def _is_holiday(self, raw: RawRow) -> bool:
        return False

    def _add_text_fields(
        self, rows: List[AttendanceRow], lines: List[str]
    ) -> List[AttendanceRow]:
        return rows

    def _parse_hourly_rate(self, lines: List[str]) -> Optional[float]:
        return None

    def _parse_company_name(self, lines: List[str]) -> str:
        return ""

    def _check_stated_hours(self, summary: ReportSummary, lines: List[str]) -> None:
        """משווה את סכום השורות לסה"כ המודפס ומזהיר על פער."""
        for line in lines:
            if self._is_hours_label(line.replace(" ", "")):
                # הנקודה העשרונית עלולה להיעלם או לגרור אחריה רעש, ולכן
                # משווים את רצף הספרות בלבד
                expected = f"{summary.total_hours:.2f}".replace(".", "").rstrip("0")
                stated = [re.sub(r"\D", "", t) for t in NUMBER_RE.findall(line)]
                if stated and not any(s.startswith(expected) for s in stated):
                    logger.warning(
                        'סכום השורות (%.2f) אינו תואם לסה"כ המודפס בדוח.',
                        summary.total_hours,
                    )
                return
