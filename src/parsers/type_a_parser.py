import re
from collections import Counter
from dataclasses import replace
from difflib import get_close_matches
from typing import List

from .base_parser import AttendanceRow, BaseParser, RawRow, TIME_RE


class TypeAParser(BaseParser):
    """דוח עם מקום עבודה, הפסקה ופירוט 100%/125%/150%/שבת."""

    time_columns = 3

    def __init__(self):
        super().__init__(report_type="A")

    def _is_hours_label(self, compact_line: str) -> bool:
        return 'סה"כשעות' in compact_line

    def _is_holiday(self, raw: RawRow) -> bool:
        # סדר המספרים: סה"כ, 100%, 125%, 150%, שבת. יום חג משולם כולו ב-150%
        return len(raw.numbers) >= 5 and 0 < raw.numbers[0] == raw.numbers[3]

    def _add_text_fields(
        self, rows: List[AttendanceRow], lines: List[str]
    ) -> List[AttendanceRow]:
        """מצרף מקום עבודה: המילה העברית שלפני שעת הכניסה."""
        locations = []
        for line in lines:
            times = list(TIME_RE.finditer(line))
            if len(times) >= 2:
                words = re.findall(r"[א-ת]{2,}", line[: times[0].start()])
                locations.append(words[-1] if words else "")

        counts = Counter(filter(None, locations))
        if not counts:
            return rows

        most_common = counts.most_common(1)[0][0]
        if len(locations) != len(rows):
            locations = [most_common] * len(rows)

        fixed = [self._snap_location(name, counts) for name in locations]
        return [replace(row, location=name) for row, name in zip(rows, fixed)]

    @staticmethod
    def _snap_location(name: str, counts: Counter) -> str:
        """
        מיישר קריאה משובשת לשם השכיח שהיא דומה לו (ירושלם -> ירושלים).
        שם שנקרא פעם אחת בלבד נחשב לשיבוש ומוחלף בשם השכיח ביותר.
        """
        ranked = [candidate for candidate, _ in counts.most_common()]
        if counts[name] < 2:
            return ranked[0]
        for candidate in ranked:
            if name in candidate or get_close_matches(name, [candidate], cutoff=0.75):
                return candidate
        return name

    def _parse_company_name(self, lines: List[str]) -> str:
        for line in lines:
            if re.search(r"בע[\"'״]+מ", line):
                return line
        return ""
