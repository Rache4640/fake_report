# Attendance Report Synthetic Data Generator

## Project Overview

This project processes attendance reports in PDF format, extracts their content using Optical Character Recognition (OCR), identifies the report type, parses the attendance data, generates synthetic data, and creates a new PDF report.

The system supports two different attendance report formats:

- **Type A**
- **Type B**

Each report type has its own parsing logic and output layout. The goal is to preserve the structure of the original report while generating new synthetic attendance data.

## How It Works

The project follows a processing pipeline consisting of the following steps:

1. **PDF Input**
   The system receives an attendance report in PDF format.

2. **Text Extraction (OCR)**
   PDF pages are converted into images using PyMuPDF. Tesseract OCR extracts the Hebrew text from the pages.

3. **Report Type Detection**
   The extracted text is analyzed to determine whether the report is Type A or Type B.

4. **Parsing**
   The appropriate parser is selected according to the detected report type. It extracts attendance rows and summary information.

5. **Synthetic Data Generation**
   New attendance data is generated while preserving the relevant report structure.

6. **HTML and PDF Generation**
   The system selects the appropriate layout and generates the final PDF report.

## Project Structure

```text
attendance_project/
│
├── main.py
│
├── src/
│   ├── pipeline.py
│   ├── ocr.py
│   │
│   ├── parsers/
│   │   ├── base_parser.py
│   │   ├── type_a_parser.py
│   │   ├── type_b_parser.py
│   │   └── parser_factory.py
│   │
│   └── generation/
│       ├── html_renderer.py
│       └── pdf_renderer.py
│
├── requirements.txt
└── README.md
```

*Note: Update this tree if your actual project contains additional folders or files.*

## Main Components

| Component | Responsibility |
|---|---|
| `main.py` | Main entry point of the application |
| `pipeline.py` | Coordinates the report-processing workflow |
| `ocr.py` | Extracts text from PDF pages using OCR |
| `base_parser.py` | Defines the shared parsing interface and workflow |
| `type_a_parser.py` | Parses Type A attendance reports |
| `type_b_parser.py` | Parses Type B attendance reports |
| `parser_factory.py` | Selects the appropriate parser |
| `html_renderer.py` | Generates the HTML report using the correct layout |
| `pdf_renderer.py` | Converts the generated HTML into a PDF |

## Technologies and Dependencies

The project uses the following technologies:

- **Python** – Main programming language.
- **PyMuPDF** – Opens PDF files and converts pages into images.
- **Tesseract OCR** – Extracts text from images.
- **pytesseract** – Python interface for Tesseract.
- **Pillow** – Image processing.
- **WeasyPrint** – Converts HTML documents into PDF files.

## Installation

### 1. Clone or Download the Project

Download the project and open its root directory.

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install Python Dependencies

If a `requirements.txt` file is available:

```bash
pip install -r requirements.txt
```

### 4. Install Tesseract OCR

Install Tesseract OCR on your computer.

Make sure the Hebrew language data file (`heb.traineddata`) is installed in the Tesseract `tessdata` directory.

For example:

```text
C:\Program Files\Tesseract-OCR\tessdata\heb.traineddata
```

Make sure the Tesseract executable path is correctly configured in the OCR module.

Example:

```python
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)
```

The installation path may be different depending on your computer.

### 5. Configure WeasyPrint

WeasyPrint may require additional system libraries on Windows.

Make sure its required dependencies are installed and that the relevant library paths are configured correctly.

## Running the Project

1. Open the project in PyCharm or a terminal.
2. Activate the virtual environment.
3. Make sure the input PDF path is correctly configured in `main.py`.
4. Run the application:

```bash
python main.py
```

The system processes the input report and creates a new synthetic PDF file.

The output path is displayed when processing finishes successfully.

## Report Types

The application supports two attendance report formats.

### Type A

Type A reports use their own attendance structure and output layout.

### Type B

Type B reports use a different structure, with different fields and summary information.

The report type must be detected before parsing and generation.

Each report type should be processed by its corresponding parser and rendered using its matching layout.

If the report type cannot be identified reliably, the system should raise an error instead of silently selecting a default layout.

## Error Handling and Troubleshooting

| Problem | Possible Solution |
|---|---|
| Tesseract executable not found | Check the Tesseract installation path and `tesseract_cmd` configuration |
| Hebrew language data not found | Make sure `heb.traineddata` is installed in the `tessdata` directory |
| Report type cannot be detected | Check the OCR output and the classification rules |
| No attendance rows found | Check whether OCR extracted the table correctly and whether the parser matches the report format |
| Both report types generate the same layout | Check report classification, parser selection, and layout selection |
| WeasyPrint fails to load | Check its system dependencies and Windows library paths |

## Testing and Validation

After making changes to the project, test both report types.

Recommended checks:

- Verify that a Type A report is detected as Type A.
- Verify that a Type B report is detected as Type B.
- Verify that each report is processed by the correct parser.
- Verify that each report uses its own output layout.
- Check that the generated PDF contains the expected headings and columns.
- Make sure the original PDF is not modified.
- Review the extracted OCR text if parsing fails.

OCR is not always perfect, especially when processing Hebrew text, tables, dates, and numbers. Therefore, the extracted text and generated output should be validated.

## Privacy

Attendance reports may contain personal information.

Use anonymized or synthetic input files whenever possible, and avoid uploading real attendance reports to public repositories.
