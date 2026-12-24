import pytest

from src.mock_generators import ReportMockFactory
from src.mock_generators.type_a_mock import split_rates
from src.parsers.base_parser import AttendanceReport, ReportSummary, worked_hours
from src.parsers.type_a_parser import TypeAParser
from src.parsers.type_b_parser import TypeBParser

REPORT_A = TypeAParser().parse(
    "02/03/2025 יום ראשון גליליון 08:00 15:00 00:30 6.50\n"
    "08/03/2025 שבת גליליון 09:00 16:00 00:30 6.50"
)
REPORT_B = TypeBParser().parse(
    "מחיר לשעה 40.00\n2/2/25 8:00 11:00 3.00\n4/2/25 8:00 11:00 3.00"
)


@pytest.mark.parametrize("seed", range(50))
def test_type_a_is_consistent(seed):
    data = ReportMockFactory.get_generator("A", seed).generate(REPORT_A)
    assert [row["date"] for row in data["rows"]] == ["02/03/2025", "08/03/2025"]
    for row in data["rows"]:
        hours = float(row["total_hours"])
        assert row["exit_time"] > row["entry_time"]
        assert hours == worked_hours(
            row["entry_time"], row["exit_time"], row["break_time"]
        )
        rates = ("rate_100", "rate_125", "rate_150", "shabbat")
        assert sum(float(row[name]) for name in rates) == pytest.approx(hours)
    assert data["rows"][1]["shabbat"] == data["rows"][1]["total_hours"]
    total = sum(float(row["total_hours"]) for row in data["rows"])
    assert float(data["summary_data"]["total_hours"]) == pytest.approx(total)


@pytest.mark.parametrize("seed", range(50))
def test_type_b_is_consistent(seed):
    data = ReportMockFactory.get_generator("B", seed).generate(REPORT_B)
    assert data["month_year"] == "02/2025"
    assert len(data["rows"]) == 28
    worked = [row for row in data["rows"] if row["entry_time"]]
    assert [row["date"] for row in worked] == ["2/2/25", "4/2/25"]
    assert all(row["exit_time"] > row["entry_time"] for row in worked)
    summary = data["summary_data"]
    pay = float(summary["total_pay"].strip("₪").replace(",", ""))
    assert pay == pytest.approx(float(summary["total_hours"]) * 40, abs=0.01)


def test_split_rates():
    assert list(split_rates(11.5, False, False).values()) == [8.0, 2.0, 1.5, 0.0]
    assert list(split_rates(6.5, False, True).values()) == [0.0, 0.0, 6.5, 0.0]
    assert list(split_rates(6.5, True, False).values()) == [0.0, 0.0, 0.0, 6.5]


def test_seed_is_reproducible():
    first, second = (
        ReportMockFactory.get_generator("A", 7).generate(REPORT_A) for _ in range(2)
    )
    assert first == second


def test_empty_report_and_unknown_type_raise():
    empty = AttendanceReport("A", [], ReportSummary(0, 0.0))
    with pytest.raises(ValueError):
        ReportMockFactory.get_generator("A").generate(empty)
    with pytest.raises(ValueError):
        ReportMockFactory.get_generator("C")
