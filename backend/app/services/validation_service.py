from decimal import Decimal

from app.schemas.quote import AmountAnomaly, QuoteData


QUOTE_FIELDS = tuple(QuoteData.model_fields.keys())


def calculate_total(data: QuoteData) -> Decimal | None:
    if data.quantity is None or data.unit_price is None:
        return None
    return data.quantity * data.unit_price


def detect_missing_fields(data: QuoteData) -> list[str]:
    return [field for field in QUOTE_FIELDS if getattr(data, field) is None]


def detect_amount_anomalies(
    customer_total_price: Decimal | None,
    calculated_total_price: Decimal | None,
) -> list[AmountAnomaly]:
    if customer_total_price is None or calculated_total_price is None:
        return []
    if customer_total_price == calculated_total_price:
        return []
    return [
        AmountAnomaly(
            customer_total_price=customer_total_price,
            calculated_total_price=calculated_total_price,
            difference=abs(customer_total_price - calculated_total_price),
        )
    ]
