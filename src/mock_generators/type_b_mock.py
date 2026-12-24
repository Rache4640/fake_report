from calendar import monthrange
from datetime import datetime
from typing import Any, Dict

from ..parsers.base_parser import (
    DATE_FORMAT, HEBREW_DAYS, AttendanceReport, to_minutes, to_time, worked_minutes,
)
from .base_mock import BaseMockGenerator


class TypeBMockGenerator(BaseMockGenerator):
    """מחולל נתונים לדוח סוג B. כמו במקור, מוצגים כל ימי החודש."""

    EMPLOYEE_NAMES = ["משה גולדשטיין", "לאה פרידמן", "אברהם שפירא", "מיכל קליין"]

    def _generate(self, template_report: AttendanceReport) -> Dict[str, Any]:
        worked = {
            datetime.strptime(row.date, DATE_FORMAT).date(): row
            for row in template_report.rows
        }
        first = min(worked)
        rows = []
        total_minutes = 0

        for day in range(1, monthrange(first.year, first.month)[1] + 1):
            current = first.replace(day=day)
            day_name = HEBREW_DAYS[current.weekday()]
            row = {
                "date": f"{current.day}/{current.month}/{current:%y}",
                "day_of_week": day_name,
                "entry_time": "",
                "exit_time": "",
                "total_hours": "",
                "notes": "",
                "is_shabbat": day_name == "שבת",
            }
            source = worked.get(current)
            if source:
                duration = (
                    to_minutes(source.exit_time) - to_minutes(source.entry_time)
                ) % (24 * 60)
                entry = to_minutes(source.entry_time) + self.random.randint(-20, 40)
                duration = max(duration + self.random.randint(-40, 60), 30)
                row["entry_time"] = to_time(entry)
                row["exit_time"] = to_time(entry + duration)
                minutes = worked_minutes(row["entry_time"], row["exit_time"])
                row["total_hours"] = f"{minutes / 60:.2f}"
                total_minutes += minutes
            rows.append(row)

        total = round(total_minutes / 60, 2)
        rate = template_report.summary.hourly_rate
        return {
            "report_type": "B",
            "month_year": f"{first:%m/%Y}",
            "employee_name": self.random.choice(self.EMPLOYEE_NAMES),
            "rows": rows,
            "summary_data": {
                "total_days": len(worked),
                "total_hours": f"{total:.2f}",
                "hourly_rate": "" if rate is None else f"₪{rate:,.2f}",
                "total_pay": "" if rate is None else f"₪{total * rate:,.2f}",
            },
        }
