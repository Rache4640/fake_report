# Attendance Report Synthetic Data Generator

Reads a scanned Hebrew attendance report (PDF), detects its type, and creates a
new PDF with the same structure and synthetic data. Every generated page is
marked as a demonstration copy.

## How it works

1. **OCR** (`src/ocr.py`) – renders each page, removes the table lines, and runs
   Tesseract twice: in Hebrew for labels, and in English for dates, times and
   numbers, which the Hebrew model often drops.
2. **Type detection** (`src/parsers/parser_factory.py`) – compares labels unique
   to each type. An unclear report raises an error.
3. **Parsing** (`src/parsers/`) – extracts the work days. Misread digits are
   corrected only when the row's printed total allows a single correction;
   anything unresolved is logged as a warning.
4. **Synthetic data** (`src/mock_generators/`) – keeps the dates, workplace,
   breaks, holidays and hourly rate; replaces the employee name and varies the
   hours. All totals are recalculated.
5. **Rendering** (`src/generation/`) – HTML to PDF with WeasyPrint.

| | Type A | Type B |
|---|---|---|
| Rows | Work days only | Every day of the month |
| Details | Workplace, break, 100% / 125% / 150% / Shabbat | Entry, exit, notes |
| Summary | Hours by rate, bonus, travel | Hourly rate and total pay |

## Installation

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Also required:

- **Tesseract OCR** with the `heb` and `eng` language files. It is looked up in
  the `TESSERACT_CMD` environment variable, then in `PATH`, then in
  `C:\Program Files\Tesseract-OCR`.
- **WeasyPrint system libraries** – see the
  [WeasyPrint installation guide](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html).

## Usage

```powershell
python main.py report.pdf
python main.py report.pdf -o result.pdf --seed 1
```

Without a path (for example, when using the IDE Run button), the program uses
`INPUT_PDF`, set at the top of `main.py`.

The report is saved as `<input>_synthetic.pdf` in the Downloads folder
(`OUTPUT_DIR` in `main.py`) and opened automatically; `--no-open` disables this. `--seed` makes
the result reproducible. The source file is never overwritten.

## Tests

```powershell
pytest
```

The tests do not need Tesseract.

## Limitations

- Overtime is a simple daily split (8 hours at 100%, 2 at 125%, the rest at
  150%), not a payroll calculation.
- In Type A, a workplace name that was read only once is treated as an OCR error
  and replaced with the most common one.
- Check the logged warnings: they mark rows or totals that did not add up.

## Privacy

Attendance reports may contain personal information. `.gitignore` excludes PDF
files and `output/`; do not commit real reports.
