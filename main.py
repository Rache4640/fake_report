import argparse
import logging
import os
import sys
from pathlib import Path
from urllib.parse import unquote

from src.pipeline import process_pdf

# ===== כאן מזינים את הנתיב לדוח המקורי (בין המירכאות) =====
# הסימן ~ מחליף את C:\Users\<שם המשתמש>, כדי שהשם לא יעלה לגיט
INPUT_PDF = r"~\Downloads\מסמכים\n_r_10_n.pdf"

# התיקייה שבה נשמר הדוח החדש
OUTPUT_DIR = Path.home() / "Downloads"


def to_path(value: str) -> Path:
    """מקבל נתיב רגיל, או כתובת file:/// שהועתקה מהדפדפן."""
    value = value.strip().strip('"')
    if value.lower().startswith("file:"):
        value = unquote(value[len("file:"):]).lstrip("/\\")
    return Path(value).expanduser()


def open_file(path: str) -> None:
    """פותח את הדוח בתוכנת ברירת המחדל. כישלון בפתיחה אינו כישלון ביצירה."""
    if not hasattr(os, "startfile"):  # קיים רק ב-Windows
        return
    try:
        os.startfile(path)
    except OSError as error:
        print(f"הקובץ נשמר, אך לא נפתח אוטומטית: {error}", file=sys.stderr)


def main() -> int:
    # במסוף Windows קידוד ברירת המחדל עלול לא לתמוך בעברית
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description="יצירת דוח נוכחות סינתטי מדוח PDF סרוק"
    )
    parser.add_argument(
        "input_pdf", type=to_path, nargs="?", default=to_path(INPUT_PDF),
        help="הדוח המקורי (ברירת מחדל: INPUT_PDF שבראש הקובץ)",
    )
    parser.add_argument(
        "-o", "--output", type=Path,
        help="קובץ הפלט (ברירת מחדל: <שם המקור>_synthetic.pdf בתיקיית ההורדות)",
    )
    parser.add_argument("--seed", type=int, help="מספר קבוע לקבלת פלט זהה בכל הרצה")
    parser.add_argument(
        "--no-open", action="store_true", help="לא לפתוח את הדוח לאחר היצירה"
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    # weasyprint ו-fontTools כותבים ליומן פרטים פנימיים רבים
    for name in ("weasyprint", "fontTools"):
        logging.getLogger(name).setLevel(logging.ERROR)

    output = args.output or OUTPUT_DIR / f"{args.input_pdf.stem}_synthetic.pdf"
    try:
        result = process_pdf(str(args.input_pdf), str(output), args.seed)
    except Exception as error:
        print(f"שגיאה: {error}", file=sys.stderr)
        return 1
    print(f"הקובץ נוצר בהצלחה: {result['output_pdf']}")
    if not args.no_open:
        open_file(result["output_pdf"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
