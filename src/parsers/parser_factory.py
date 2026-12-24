import logging
import re

from .base_parser import BaseParser
from .type_a_parser import TypeAParser
from .type_b_parser import TypeBParser

logger = logging.getLogger(__name__)

# סימנים שמופיעים רק באחד מהסוגים. "שבת" מופיעה בשניהם ולכן אינה סימן.
TYPE_A_MARKERS = ["הנשר", "מקום", "הפסקה", "125%", "150%"]
TYPE_B_MARKERS = [
    "מחירלשעה", "סהכלתשלום", "שעותחודשיות", "ימיעבודהלחודש", "כרטיסעובד",
]


def normalize_text(text: str) -> str:
    """מסיר רווחים ופיסוק. % נשמר, כדי ש-15:00 לא ייראה כמו 150%."""
    return re.sub(r"[^\w%]", "", text)


def get_parser(raw_text: str) -> BaseParser:
    normalized = normalize_text(raw_text)
    a_matches = [marker for marker in TYPE_A_MARKERS if marker in normalized]
    b_matches = [marker for marker in TYPE_B_MARKERS if marker in normalized]
    logger.debug("סימני A: %s, סימני B: %s", a_matches, b_matches)

    if len(a_matches) == len(b_matches):
        raise ValueError(
            "לא ניתן לזהות את סוג הדוח. "
            f"סימני A: {a_matches}, סימני B: {b_matches}"
        )
    return TypeAParser() if len(a_matches) > len(b_matches) else TypeBParser()
