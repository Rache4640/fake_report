import pymupdf
import pytest

from src import pipeline
from src.generation.html_renderer import HtmlRenderer
from src.ocr import OcrResult

SAMPLES = {
    "A": 'חברה לדוגמה בע"מ\nמקום הפסקה\n02/10/2022 יום ראשון ירושלים 08:00 15:00 00:30 6.50',
    "B": "כרטיס עובד\nמחיר לשעה 40.15\n1/1/23 8:01 11:05 3.07",
}


@pytest.mark.parametrize("report_type", ["A", "B"])
def test_pipeline_creates_single_page_pdf(tmp_path, monkeypatch, report_type):
    """התהליך המלא, עם פלט OCR קבוע במקום Tesseract."""
    text = SAMPLES[report_type]
    monkeypatch.setattr(
        pipeline, "extract_text_from_pdf", lambda path: OcrResult(text, text)
    )
    source = tmp_path / "source.pdf"
    source.write_bytes(b"original")
    output = tmp_path / "new" / "out.pdf"

    result = pipeline.process_pdf(str(source), str(output), seed=1)

    assert result["detected_type"] == report_type
    assert source.read_bytes() == b"original"
    with pymupdf.open(output) as document:
        assert len(document) == 1


def test_source_is_never_overwritten(tmp_path):
    source = tmp_path / "source.pdf"
    source.write_bytes(b"original")
    with pytest.raises(ValueError):
        pipeline.process_pdf(str(source), str(source))
    assert source.read_bytes() == b"original"


def test_html_escapes_values_and_shows_footer():
    page = HtmlRenderer().render_html_string({
        "report_type": "A", "rows": [], "summary_data": {},
        "employee_name": "<b>x</b>", "footer_text": "עותק הדגמה",
    })
    assert "&lt;b&gt;x&lt;/b&gt;" in page
    assert "עותק הדגמה" in page
