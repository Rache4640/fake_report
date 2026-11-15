from typing import Any
from .base_mock import BaseMockGenerator
from .type_a_mock import TypeAMockGenerator
from .type_b_mock import TypeBMockGenerator


class ReportMockFactory:
    """מחלקת Factory המרכזית לניתוב ויצירת נתונים פיקטיביים לפי סוג הדוח"""

    @staticmethod
    def get_generator(report_type: str) -> BaseMockGenerator:
        """
        מחזירה את מחולל הנתונים המתאים בהתאם לסוג הדוח ('A' או 'B').
        """
        report_type_upper = report_type.upper()

        if report_type_upper == 'A':
            return TypeAMockGenerator()
        elif report_type_upper == 'B':
            return TypeBMockGenerator()
        else:
            raise ValueError(f"סוג דוח לא מוכר: {report_type}. יש לבחור בין 'A' ל-'B'.")