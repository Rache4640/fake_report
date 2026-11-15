import re


def clean_raw_ocr_text(raw_text: str) -> str:
    """
    מקבלת מחרוזת OCR גולמית ומבצעת בה סדרת פעולות ניקוי ונרמול
    כדי להכין אותה לשלב הפרסור.
    """
    if not raw_text or not isinstance(raw_text, str):
        return ""

    # שלב 1: תיקון שיבושי OCR נפוצים (Heuristics)
    # תיקון קווים אנכיים או אותיות L קטנות/I גדולות שזוהו בטעות במקום הספרה 1 בתוך תאריכים או שעות
    # דוגמה לתיקון בטוח: החלפת '|' בודד שמוקף ברווחים או בספרות
    normalized_text = re.sub(r'(?<=\d)[|lI](?=\d)', '1', raw_text)
    normalized_text = re.sub(r'(?<=[ \t])[|lI](?=\d)', '1', normalized_text)

    # הסרת סמני עמודים שנוצרו על ידי קובץ ה-OCR (למשל "--- עמוד 1 ---") אם הם מפריעים,
    # או השארתם אם שלב הפרסור יודע להתמודד איתם. לצורך הדוגמה נשאיר או ננקה בהתאם לצורך.

    # שלב 2: נרמול מעברי שורה (המרת כל סוגי ירידות השורה לסטנדרט אחיד)
    normalized_text = normalized_text.replace('\r\n', '\n').replace('\r', '\n')

    # שלב 3: פיצול לשורות וניקוי רווחים מיותרים מצידי כל שורה (Whitespace stripping)
    lines = [line.strip() for line in normalized_text.splitlines()]

    # שלב 4: הסרת שורות ריקות לחלוטין שנוצרו כתוצאה מרעשי סריקה
    non_empty_lines = [line for line in lines if line]

    # שלב 5: איחוד שורות כפולות או רווחים פנימיים מוגזמים בתוך השורה
    cleaned_lines = []
    for line in non_empty_lines:
        # החלפת רצף של מספר רווחים ברווח יחיד כדי למנוע שיבוש בפירוק העמודות בהמשך
        cleaned_line = re.sub(r'[ \t]+', ' ', line)
        cleaned_lines.append(cleaned_line)

    # חיבור מחדש של השורות למחרוזת נקייה אחת
    return "\n".join(cleaned_lines)


if __name__ == "__main__":
    # בדיקה מקומית פשוטה לוודא שהפונקציה עובדת כצפוי
    sample_ocr = "   עובד:  ישראל ישראלי   \n\n   |2/03/2026   08:00   17:00   "
    print("--- לפני ניקוי ---")
    print(repr(sample_ocr))

    print("\n--- אחרי ניקוי ---")
    print(repr(clean_raw_ocr_text(sample_ocr)))