from abc import ABC, abstractmethod
from typing import Any


class BaseMockGenerator(ABC):
    """מחלקת בסיס (חוזה אחיד) לכל מחוללי הנתונים הפיקטיביים במערכת"""

    @abstractmethod
    def generate(self, template_report: Any) -> Any:
        pass