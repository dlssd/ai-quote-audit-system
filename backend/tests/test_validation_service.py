from decimal import Decimal

from app.schemas.quote import QuoteData
from app.services.validation_service import (
    calculate_total,
    detect_amount_anomalies,
    detect_missing_fields,
)


def test_calculates_total_in_python() -> None:
    data = QuoteData(quantity=Decimal("20"), unit_price=Decimal("380"))
    assert calculate_total(data) == Decimal("7600")


def test_total_is_none_when_quantity_or_price_is_missing() -> None:
    assert calculate_total(QuoteData(quantity=20)) is None
    assert calculate_total(QuoteData(unit_price=380)) is None


def test_detects_all_null_fields() -> None:
    missing = detect_missing_fields(QuoteData(customer_name="测试客户"))
    assert "customer_name" not in missing
    assert "unit_price" in missing
    assert "surface_treatment" in missing


def test_amount_mismatch_uses_absolute_difference() -> None:
    anomalies = detect_amount_anomalies(Decimal("6800"), Decimal("7600"))
    assert len(anomalies) == 1
    assert anomalies[0].difference == Decimal("800")


def test_missing_customer_total_is_not_an_anomaly() -> None:
    assert detect_amount_anomalies(None, Decimal("7600")) == []
