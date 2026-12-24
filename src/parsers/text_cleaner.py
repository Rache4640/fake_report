import re

# סימני כיווניות בלתי נראים ש-Tesseract מוסיף לטקסט עברי
_BIDI_MARKS = re.compile(r"[\u200e\u200f\u202a-\u202e\u2066-\u2069]")


def clean_raw_ocr_text(raw_text: str) -> str:
    """מנקה טקסט OCR: סימני כיווניות, רווחים כפולים ושורות ריקות."""
    if not isinstance(raw_text, str):
        return ""

    text = _BIDI_MARKS.sub("", raw_text)
    # קו או אות בין שתי ספרות הם הספרה 1. קו שלפני מספר הוא גבול טבלה
    # ואסור להמיר אותו, אחרת 1/1/23 הופך ל-11/1/23.
    text = re.sub(r"(?<=\d)[|lI](?=\d)", "1", text)

    lines = (re.sub(r"\s+", " ", line).strip() for line in text.splitlines())
    return "\n".join(line for line in lines if line)
