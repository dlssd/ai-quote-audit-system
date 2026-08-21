from app.ai.base import AIExtractor
from app.ai.mock_extractor import MockAIExtractor
from app.ai.real_extractor import RealAIExtractor
from app.core.config import AISettings
from app.core.exceptions import AIConfigurationError
from app.schemas.quote import QuoteData


class InvalidModeAIExtractor(AIExtractor):
    def __init__(self, mode: str) -> None:
        self.mode = mode

    def extract(self, raw_text: str) -> QuoteData:
        raise AIConfigurationError(
            f"不支持的 AI_MODE：{self.mode}，仅支持 mock 或 real"
        )


def create_ai_extractor(settings: AISettings) -> AIExtractor:
    if settings.mode == "mock":
        return MockAIExtractor()
    if settings.mode == "real":
        return RealAIExtractor(settings)
    return InvalidModeAIExtractor(settings.mode)
