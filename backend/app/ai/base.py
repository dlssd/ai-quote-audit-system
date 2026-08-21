from abc import ABC, abstractmethod

from app.schemas.quote import QuoteData


class AIExtractor(ABC):
    """Extract explicit facts only; business calculations do not belong here."""

    @abstractmethod
    def extract(self, raw_text: str) -> QuoteData:
        raise NotImplementedError
