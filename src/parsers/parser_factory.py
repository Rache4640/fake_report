
import re

from parsers.base_parser import BaseParser
from parsers.type_a_parser import TypeAParser
from parsers.type_b_parser import TypeBParser


def normalize_text(text: str) -> str:
    """מסיר רווחים וסימני פיסוק כדי להתמודד עם שיבושי OCR."""
    text = text.replace("\u200e", "").replace("\u200f", "")
    return re.sub(r"[^\w]", "", text)


def get_parser(raw_text: str) -> BaseParser:
    normalized = normalize_text(raw_text)

    # סימנים ייחודיים לדוח מסוג B
    type_b_markers = [
        "מחירלשעה",
        "סהכלתשלום",
        "סהכשתשלום",
        "שעותחודשיות",
    ]

    b_matches = [
        marker for marker in type_b_markers
        if marker in normalized
    ]

    if len(b_matches) >= 2:
        print(f"זוהה דוח מסוג B. סימנים: {b_matches}")
        return TypeBParser()

    # סימנים ייחודיים לדוח מסוג A
    type_a_markers = [
        "מקום",
        "הפסקה",
        "125",
        "150",
        "שבת",
    ]

    a_matches = [
        marker for marker in type_a_markers
        if marker in normalized
    ]

    if len(a_matches) >= 2:
        print(f"זוהה דוח מסוג A. סימנים: {a_matches}")
        return TypeAParser()

    raise ValueError(
        f"לא ניתן לזהות את סוג הדוח. "
        f"סימני A: {a_matches}, סימני B: {b_matches}"
    )

