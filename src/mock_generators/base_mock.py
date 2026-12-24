import random
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from ..parsers.base_parser import AttendanceReport


class BaseMockGenerator(ABC):
    """
    חוזה אחיד למחוללי הנתונים הסינתטיים.

    הדוח המקורי משמש תבנית: הימים והמבנה נשמרים, והשעות והשם מוחלפים.
    seed קבוע מאפשר לקבל שוב את אותו הפלט.
    """

    def __init__(self, seed: Optional[int] = None):
        self.random = random.Random(seed)

    def generate(self, template_report: AttendanceReport) -> Dict[str, Any]:
        if not template_report.rows:
            raise ValueError("אין שורות נתונים בדוח; אין ממה ליצור דוח סינתטי.")
        return self._generate(template_report)

    @abstractmethod
    def _generate(self, template_report: AttendanceReport) -> Dict[str, Any]:
        """יוצרת את הנתונים מדוח שיש בו לפחות שורה אחת."""
