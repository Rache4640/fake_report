import logging

import pytest

from src.parsers.base_parser import reconcile_times
from src.parsers.parser_factory import get_parser
from src.parsers.text_cleaner import clean_raw_ocr_text
from src.parsers.type_a_parser import TypeAParser
from src.parsers.type_b_parser import TypeBParser

TYPE_A_TEXT = (
    'חברה לדוגמה בע"מ\n'
    "תאריך יום מקום כניסה יציאה הפסקה\n"
    "02/10/2022 יום ראשון ירושלים 08:00 15:00 00:30 6.50"
)


def test_parser_factory_type_b():
    raw_text = "כרטיס עובד לחודש: ינואר\nהערות\n1/1/23 8:01 11:05 3.07"
    parser = get_parser(raw_text)
    assert isinstance(parser, TypeBParser)
    assert parser.report_type == "B"


def test_parser_factory_type_a():
    parser = get_parser(TYPE_A_TEXT)
    assert isinstance(parser, TypeAParser)
    assert parser.report_type == "A"


@pytest.mark.parametrize("text", ["", "טקסט כלשהו 15:00 12:50", "הפסקה מחיר לשעה"])
def test_unknown_report_type_raises(text):
    with pytest.raises(ValueError):
        get_parser(text)


def test_type_a_parsing_flow():
    report = TypeAParser().parse(TYPE_A_TEXT)
    assert report.company_name == 'חברה לדוגמה בע"מ'
    assert report.summary.total_days == 1
    assert report.summary.total_hours == 6.5
    row = report.rows[0]
    assert (row.date, row.day_of_week, row.location) == (
        "02/10/2022", "ראשון", "ירושלים",
    )
    assert (row.entry_time, row.exit_time, row.break_time) == (
        "08:00", "15:00", "00:30",
    )


def test_type_a_reversed_numeric_text_and_holiday():
    """כך נראה הפלט האמיתי של הזיהוי המספרי: הפוך, עם נקודות חסרות."""
    numeric = (
        "0.00 0.00 0.00 650 6.50 00:30 15:00 08:00 jrva jweror 16/10/2022\n"
        "0.00 650 0.00 0.00 6.50 00:30 15:00 08:00 jr nw or 17/10/2022\n"
        "19.50 6.50 0.00 117.00 143.00 11:00 22"
    )
    rows = TypeAParser().parse("", numeric).rows
    assert [row.date for row in rows] == ["16/10/2022", "17/10/2022"]
    assert [row.entry_time for row in rows] == ["08:00", "08:00"]
    assert [row.is_holiday for row in rows] == [False, True]


def test_type_b_repairs_misread_rows():
    numeric = (
        "3.07 11:05 8:04 wR 1/1/23\n"
        "3.00 11:03 = 8:03 ay 24/23\n"  # תאריך פגום
        "2.88 10:57, 8:04 wy 3/1/23\n"
        "— | wnn 5/1/23\n"  # יום ללא עבודה
        "3.03 14:12 8:10 nw 23/4/23,\n"  # חודש ושעה שגויים
        "317 14:10 8:00 ww 31/1/23 |"
    )
    report = TypeBParser().parse("מחירלשעה 4015 ₪", numeric)
    assert [(r.date[:5], r.entry_time, r.exit_time) for r in report.rows] == [
        ("01/01", "08:01", "11:05"),
        ("02/01", "08:03", "11:03"),
        ("03/01", "08:04", "10:57"),
        ("23/01", "08:10", "11:12"),
        ("31/01", "08:00", "11:10"),
    ]
    assert report.summary.hourly_rate == 40.15


def test_warns_when_hours_do_not_match_printed_total(caplog):
    row = "1/1/23 8:00 11:00 3.00"
    with caplog.at_level(logging.WARNING):
        TypeBParser().parse(f"שעות חודשיות 3.00\n{row}")
        assert not caplog.records
        TypeBParser().parse(f"שעות חודשיות 63.02\n{row}")
        assert len(caplog.records) == 1


def test_reconcile_does_not_guess():
    assert reconcile_times("8:00", "11:00", "00:00", 5.5) is None


def test_table_border_is_not_read_as_digit():
    assert clean_raw_ocr_text("| |2/1/23  8:00") == "| |2/1/23 8:00"
