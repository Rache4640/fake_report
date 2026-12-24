from typing import Optional

from .base_mock import BaseMockGenerator
from .type_a_mock import TypeAMockGenerator
from .type_b_mock import TypeBMockGenerator


class ReportMockFactory:
    """בוחר מחולל נתונים לפי סוג הדוח."""

    _GENERATORS = {"A": TypeAMockGenerator, "B": TypeBMockGenerator}

    @classmethod
    def get_generator(
        cls, report_type: str, seed: Optional[int] = None
    ) -> BaseMockGenerator:
        try:
            return cls._GENERATORS[report_type.upper()](seed)
        except KeyError:
            raise ValueError(
                f"סוג דוח לא מוכר: {report_type}. יש לבחור בין 'A' ל-'B'."
            ) from None
