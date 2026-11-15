import random
from datetime import date, timedelta
from typing import Any, Dict
from .base_mock import BaseMockGenerator


class TypeAMockGenerator(BaseMockGenerator):
    """מחולל נתונים פיקטיביים מלא, מחושב ומגוון עבור דוח סוג A"""

    EMPLOYEE_NAMES = ["אבי כהן", "דוד לוי", "יוסף מזרחי", "משה אברהמי", "חיים פרץ"]
    LOCATIONS = ["גליליון", "תל אביב", "חיפה", "ירושלים", "באר שבע"]
    HEBREW_DAYS = ["שני", "שלישי", "רביעי", "חמישי", "שישי", "שבת", "ראשון"]

    def generate(self, template_report: Any) -> Dict[str, Any]:
        rows = []
        total_100 = 0.0
        total_125 = 0.0
        total_150 = 0.0
        total_shabbat = 0.0

        current_date = date(2022, 10, 2)  # מתחיל מיום ראשון

        while len(rows) < 22:
            weekday_idx = current_date.weekday()  # 0=שני ... 4=שישי, 5=שבת, 6=ראשון

            # דילוג על ימי שישי ושבת ברוב המקרים (עם סיכוי קטן למשמרת שבת כמו במקור)
            if weekday_idx == 4 or (weekday_idx == 5 and random.random() > 0.25):
                current_date += timedelta(days=1)
                continue

            day_name = self.HEBREW_DAYS[weekday_idx]
            is_shabbat = (weekday_idx == 5)

            # הגרלת שעת כניסה ומשך עבודה (כולל ימים של שעות נוספות)
            entry_hour = random.choice([8, 9])
            entry_minute = random.choice([0, 15, 30, 45])

            work_hours = random.choices([7, 8, 9, 10, 11], weights=[2, 4, 3, 2, 1])[0]
            work_minutes = random.choice([0, 15, 30, 45])

            total_entry_mins = (entry_hour * 60) + entry_minute
            total_work_mins = (work_hours * 60) + work_minutes
            total_exit_mins = total_entry_mins + total_work_mins

            exit_hour = (total_exit_mins // 60) % 24
            exit_minute = total_exit_mins % 60

            # הפסקה משתנה (30 או 45 דקות במשמרות ארוכות)
            break_minutes = 45 if work_hours >= 10 else 30
            break_str = f"00:{break_minutes:02d}"

            net_hours = round(max((total_work_mins - break_minutes) / 60, 0), 2)

            # חלוקה אמיתית לאחוזים (עד 8 שעות רגילות, עד שעתיים 125%, והשאר 150%)
            if is_shabbat:
                r_100, r_125, r_150, r_shabbat = 0.0, 0.0, 0.0, net_hours
            else:
                r_100 = min(net_hours, 8.0)
                rem = round(max(net_hours - 8.0, 0.0), 2)
                r_125 = min(rem, 2.0)
                r_150 = round(max(rem - 2.0, 0.0), 2)
                r_shabbat = 0.0

            total_100 += r_100
            total_125 += r_125
            total_150 += r_150
            total_shabbat += r_shabbat

            rows.append({
                "date": current_date.strftime("%d/%m/%Y"),
                "day_of_week": f"יום {day_name}" if not is_shabbat else "שבת",
                "entry_time": f"{entry_hour:02d}:{entry_minute:02d}",
                "exit_time": f"{exit_hour:02d}:{exit_minute:02d}",
                "location": random.choice(self.LOCATIONS),
                "break_time": break_str,
                "total_hours": f"{net_hours:.2f}",
                "rate_100": f"{r_100:.2f}",
                "rate_125": f"{r_125:.2f}",
                "rate_150": f"{r_150:.2f}",
                "shabbat": f"{r_shabbat:.2f}"
            })

            current_date += timedelta(days=1)

        grand_total_hours = total_100 + total_125 + total_150 + total_shabbat

        return {
            "report_type": "A",
            "company_name": "נ.ע. הנשר כח אדם בע\"מ",
            "employee_name": random.choice(self.EMPLOYEE_NAMES),
            "rows": rows,
            "summary_data": {
                "total_days": len(rows),
                "total_hours": f"{grand_total_hours:.2f}",
                "rate_100": f"{total_100:.2f}",
                "rate_125": f"{total_125:.2f}",
                "rate_150": f"{(total_150 + total_shabbat):.2f}",
                "bonus": random.choice(["0", "200", "350"]),
                "travel": random.choice(["250", "400", "500"])
            }
        }