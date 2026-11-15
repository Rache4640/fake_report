# generation/base_renderer.py

from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseRenderer(ABC):
    """מחלקת בסיס אבסטרקטית לרינדור ויצירת פלטים"""

    @abstractmethod
    def render(self, report_data: Dict[str, Any], output_path: Any) -> None:
        """מתודה אבסטרקטית לרינדור הנתונים ויצירת הקובץ הסופי"""
        pass