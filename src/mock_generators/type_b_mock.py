import random
from datetime import date, timedelta
from typing import Any, Dict
from .base_mock import BaseMockGenerator


class TypeBMockGenerator(BaseMockGenerator):
    """מחולל נתונים פיקטיביים מלא, מחושב ומגוון עבור דוח סוג B"""

    EMPLOYEE_NAMES = ["משה גולדשטיין", "לאה פרידמן", "אברהם שפירא", "מיכל קליין"]

    def generate(self, template_report: Any) -> Dict[str, Any]:
        """
        מייצר נתונים פיקטיביים מלאים ומחושבים לדוח סוג B בהתבסס על התבנית,
        עם גיוון ריאלי בשעות, תאריכים והערות.
        """
        rows = []
        total_monthly_hours = 0.0

        current_date = date(2023, 1, 1)  # תחילת חודש ינואר 2023 כמקור לדוגמה
        hourly_rate = 32.35  # תעריף שעתי תואם למקור

        while len(rows) < 20:
            py_weekday = current_date.weekday()

            # התאמת היום בשבוע לשמות בעברית (ראשון עד שבת)
            if py_weekday == 6:
                day_name = "ראשון"
            elif py_weekday == 0:
                day_name = "שני"
            elif py_weekday == 1:
                day_name = "שלישי"
            elif py_weekday == 2:
                day_name = "רביעי"
            elif py_weekday == 3:
                day_name = "חמישי"
            elif py_weekday == 4:
                day_name = "שישי"
            else:
                day_name = "שבת"

            # דילוג על סופי שבוע ברוב המקרים כדי לשמור על רצף הגיוני של כרטיס עובד
            if py_weekday in [4, 5] and random.random() > 0.15:
                current_date += timedelta(days=1)
                continue

            # הגרלת שעת כניסה ומשך עבודה מגוון
            entry_hour = random.choice([8, 9, 10])
            entry_minute = random.choice([0, 15, 30])

            work_hours = random.randint(2, 5)
            work_minutes = random.choice([0, 30, 45])

            total_entry_mins = (entry_hour * 60) + entry_minute
            total_work_mins = (work_hours * 60) + work_minutes
            total_exit_mins = total_entry_mins + total_work_mins

            exit_hour = (total_exit_mins // 60) % 24
            exit_minute = total_exit_mins % 60

            hours_worked = round(total_work_mins / 60, 2)
            total_monthly_hours += hours_worked

            rows.append({
                "date": current_date.strftime("%d/%m/%y"),
                "day_of_week": day_name,
                "entry_time": f"{entry_hour:02d}:{entry_minute:02d}",
                "exit_time": f"{exit_hour:02d}:{exit_minute:02d}",
                "total_hours": f"{hours_worked:.2f}",
                "notes": random.choice(["", "", "אישור חריגה", "עבודה מהבית"])
            })

            current_date += timedelta(days=1)

        total_pay = round(total_monthly_hours * hourly_rate, 2)

        return {
            "report_type": 'B',
            "month_year": "01/2023",
            "employee_name": random.choice(self.EMPLOYEE_NAMES),
            "rows": rows,
            "summary_data": {
                "total_days": len(rows),
                "total_hours": f"{total_monthly_hours:.2f}",
                "hourly_rate": f"₪{hourly_rate:.2f}",
                "total_pay": f"₪{total_pay:,.2f}"
            }
        }