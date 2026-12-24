REPORT_LAYOUTS = {
    "A": {
        "columns": [
            ("תאריך", "date"),
            ("יום", "day_of_week"),
            ("מקום", "location"),
            ("כניסה", "entry_time"),
            ("יציאה", "exit_time"),
            ("הפסקה", "break_time"),
            ('סה"כ', "total_hours"),
            ("100%", "rate_100"),
            ("125%", "rate_125"),
            ("150%", "rate_150"),
            ("שבת", "shabbat"),
        ],
        # שורת הסיכום שבתחתית הטבלה: עמודה -> שדה ב-summary_data
        "totals": {
            "date": "total_days",
            "break_time": "break_time",
            "total_hours": "total_hours",
            "rate_100": "rate_100",
            "rate_125": "rate_125",
            "rate_150": "rate_150",
            "shabbat": "shabbat",
        },
        "summary": [
            ("ימים", "total_days"),
            ('סה"כ שעות', "total_hours"),
            ("שעות 100%", "rate_100"),
            ("שעות 125%", "rate_125"),
            ("שעות 150%", "rate_150"),
            ("שבת 150%", "shabbat"),
            ("בונוס", "bonus"),
            ("נסיעות", "travel"),
        ],
    },
    "B": {
        "columns": [
            ("תאריך", "date"),
            ("יום בשבוע", "day_of_week"),
            ("שעת כניסה", "entry_time"),
            ("שעת יציאה", "exit_time"),
            ('סה"כ שעות', "total_hours"),
            ("הערות", "notes"),
        ],
        "totals": {},
        "summary": [
            ('סה"כ ימי עבודה לחודש', "total_days"),
            ('סה"כ שעות חודשיות', "total_hours"),
            ("מחיר לשעה", "hourly_rate"),
            ('סה"כ לתשלום', "total_pay"),
        ],
    },
}
