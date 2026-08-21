from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator


class QuoteStatus(str, Enum):
    PENDING_REVIEW = "PENDING_REVIEW"
    CONFIRMED = "CONFIRMED"


NonNegativeDecimal = Annotated[Decimal, Field(ge=0)]
PositiveDecimal = Annotated[Decimal, Field(gt=0)]


class QuoteData(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    customer_name: str | None = None
    product_name: str | None = None
    specification: str | None = None
    material: str | None = None
    length: PositiveDecimal | None = None
    height: PositiveDecimal | None = None
    quantity: PositiveDecimal | None = None
    unit_price: NonNegativeDecimal | None = None
    customer_total_price: NonNegativeDecimal | None = None
    delivery_requirement: str | None = None
    surface_treatment: str | None = None

    @field_validator(
        "customer_name",
        "product_name",
        "specification",
        "material",
        "delivery_requirement",
        "surface_treatment",
        mode="before",
    )
    @classmethod
    def empty_string_to_none(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value


class AnalyzeQuoteRequest(BaseModel):
    raw_text: str = Field(min_length=1, max_length=20_000)

    @field_validator("raw_text")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("原始报价文本不能为空")
        return value


class ConfirmQuoteRequest(BaseModel):
    confirmed_result: QuoteData


class AmountAnomaly(BaseModel):
    type: str = "AMOUNT_MISMATCH"
    message: str = "客户填写金额与程序计算金额不一致"
    customer_total_price: Decimal
    calculated_total_price: Decimal
    difference: Decimal


class QuoteResponse(BaseModel):
    id: int
    raw_text: str
    ai_result: QuoteData
    confirmed_result: QuoteData | None
    calculated_total_price: Decimal | None
    customer_total_price: Decimal | None
    missing_fields: list[str]
    anomalies: list[AmountAnomaly]
    status: QuoteStatus
    created_at: datetime
    updated_at: datetime
    confirmed_at: datetime | None


class QuoteListResponse(BaseModel):
    items: list[QuoteResponse]
    total: int
    limit: int
    offset: int
