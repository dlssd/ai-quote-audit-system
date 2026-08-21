from app.ai.base import AIExtractor
from app.db.repository import QuoteRepository
from app.schemas.quote import QuoteData, QuoteResponse
from app.services.validation_service import (
    calculate_total,
    detect_amount_anomalies,
    detect_missing_fields,
)


class QuoteService:
    def __init__(self, repository: QuoteRepository, extractor: AIExtractor) -> None:
        self.repository = repository
        self.extractor = extractor

    def analyze(self, raw_text: str) -> QuoteResponse:
        ai_result = self.extractor.extract(raw_text)
        return self._create_pending(raw_text, ai_result)

    def confirm(self, quote_id: int, confirmed_result: QuoteData) -> QuoteResponse:
        calculated_total = calculate_total(confirmed_result)
        missing_fields = detect_missing_fields(confirmed_result)
        anomalies = detect_amount_anomalies(
            confirmed_result.customer_total_price, calculated_total
        )
        return self.repository.confirm(
            quote_id,
            confirmed_result,
            calculated_total,
            missing_fields,
            anomalies,
        )

    def _create_pending(self, raw_text: str, ai_result: QuoteData) -> QuoteResponse:
        calculated_total = calculate_total(ai_result)
        missing_fields = detect_missing_fields(ai_result)
        anomalies = detect_amount_anomalies(ai_result.customer_total_price, calculated_total)
        return self.repository.create(
            raw_text, ai_result, calculated_total, missing_fields, anomalies
        )
