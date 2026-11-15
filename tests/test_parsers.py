import pytest
from parsers.parser_factory import get_parser
from parsers.type_a_parser import TypeAParser
from parsers.type_b_parser import TypeBParser


def test_parser_factory_type_b():
    """בדיקה שהפוקטורי מזהה נכון דוח מסוג B לפי מילות מפתח."""
    raw_text = "כרטיס עובד לחודש: ינואר\nהערות\n1/1/23 8:01 11:05 3.07"
    parser = get_parser(raw_text)
    assert isinstance(parser, TypeBParser)
    assert parser.report_type == "TYPE_B"


def test_parser_factory_type_a():
    """בדיקה שהפוקטורי מזהה נכון דוח מסוג A."""
    raw_text = 'נ.ע. הנשר כח אדם בע"מ\n02/10/2022 יום ראשון גליליון 08:00 15:00 00:30 6.50'
    parser = get_parser(raw_text)
    assert isinstance(parser, TypeAParser)
    assert parser.report_type == "TYPE_A"


def test_type_a_parsing_flow():
    """בדיקת תהליך הפרסור המלא (Template Method) עבור דוח סוג A."""
    raw_text = 'נ.ע. הנשר כח אדם בע"מ\n02/10/2022 יום ראשון גליליון 08:00 15:00 00:30 6.50'
    parser = TypeAParser()
    report = parser.parse(raw_text)

    assert report.report_type == "TYPE_A"
    assert len(report.rows) > 0
    assert report.rows[0].date == "02/10/2022"