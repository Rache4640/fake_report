from typing import Any, Dict

from ..parsers.base_parser import (
    AttendanceReport, to_minutes, to_time, worked_hours,
)
from .base_mock import BaseMockGenerator

RATE_FIELDS = ("rate_100", "rate_125", "rate_150", "shabbat")


def split_rates(hours: float, is_shabbat: bool, is_holiday: bool) -> Dict[str, float]:
    """8 שעות ראשונות ב-100%, שעתיים ב-125%, והיתר ב-150%."""
    rates = dict.fromkeys(RATE_FIELDS, 0.0)
    if is_shabbat:
        rates["shabbat"] = hours
    elif is_holiday:
        rates["rate_150"] = hours
    else:
        rates["rate_100"] = min(hours, 8.0)
        rates["rate_125"] = min(max(hours - 8.0, 0.0), 2.0)
        rates["rate_150"] = max(hours - 10.0, 0.0)
    return rates


class TypeAMockGenerator(BaseMockGenerator):
    """מחולל נתונים לדוח סוג A."""

    EMPLOYEE_NAMES = ["אבי כהן", "דוד לוי", "יוסף מזרחי", "משה אברהמי", "חיים פרץ"]

    def _generate(self, template_report: AttendanceReport) -> Dict[str, Any]:
        rows = []
        totals = dict.fromkeys(("total_hours", *RATE_FIELDS), 0.0)
        break_minutes = 0

        for source in template_report.rows:
            break_length = to_minutes(source.break_time)
            duration = (
                to_minutes(source.exit_time) - to_minutes(source.entry_time)
            ) % (24 * 60)
            entry = to_minutes(source.entry_time) + self.random.choice(
                [-30, -15, 0, 15, 30, 45]
            )
            duration = max(
                duration + self.random.choice([-60, -30, -15, 0, 15, 30, 60, 90, 150]),
                break_length + 60,
            )
            entry_time, exit_time = to_time(entry), to_time(entry + duration)

            hours = worked_hours(entry_time, exit_time, source.break_time)
            is_shabbat = source.day_of_week == "שבת"
            rates = split_rates(hours, is_shabbat, source.is_holiday)

            break_minutes += break_length
            for name, value in {"total_hours": hours, **rates}.items():
                totals[name] += value

            rows.append({
                "date": source.date,
                "day_of_week": "שבת" if is_shabbat else f"יום {source.day_of_week}",
                "location": source.location,
                "entry_time": entry_time,
                "exit_time": exit_time,
                "break_time": source.break_time,
                "total_hours": f"{hours:.2f}",
                **{name: f"{value:.2f}" for name, value in rates.items()},
                "is_shabbat": is_shabbat,
            })

        return {
            "report_type": "A",
            "company_name": template_report.company_name,
            "employee_name": self.random.choice(self.EMPLOYEE_NAMES),
            "rows": rows,
            "summary_data": {
                "total_days": len(rows),
                "break_time": f"{break_minutes // 60:02d}:{break_minutes % 60:02d}",
                **{name: f"{value:.2f}" for name, value in totals.items()},
                "bonus": self.random.choice(["0", "200", "350"]),
                "travel": self.random.choice(["250", "400", "500"]),
            },
        }
