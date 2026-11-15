REPORT_LAYOUTS = {
    "A": {
        "summary_on_top": True,
        "columns": [
            ("תאריך", "date"),
            ("יום בשבוע", "day_of_week"),
            ("שעת כניסה", "entry_time"),
            ("שעת יציאה", "exit_time"),
            ("מקום", "location"),
            ("הפסקה", "break_time"),
            ('סה"כ שעות', "total_hours"),
            ("100%", "rate_100"),
            ("125%", "rate_125"),
            ("150%", "rate_150"),
            ("שבת", "shabbat"),
        ],
    },
    "B": {
        "summary_on_top": False,
        "columns": [
            ("תאריך", "date"),
            ("יום", "day_of_week"),
            ("כניסה", "entry_time"),
            ("יציאה", "exit_time"),
            ('סה"כ שעות', "total_hours"),
            ("הערות", "notes"),
        ],
    },
}