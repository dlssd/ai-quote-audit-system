from __future__ import annotations

import re
from decimal import Decimal

from app.ai.base import AIExtractor
from app.schemas.quote import QuoteData


class MockAIExtractor(AIExtractor):
    """Conservative label-based extractor for API-key-free demonstrations.

    It extracts only values explicitly present after known Chinese labels. It does
    not infer absent fields and does not calculate totals.
    """

    _label_groups = {
        "customer_name": ("客户名称", "客户"),
        "product_name": ("产品名称", "产品"),
        "specification": ("规格原文", "规格"),
        "material": ("材质",),
        "quantity": ("数量",),
        "unit_price": ("单价",),
        "customer_total_price": ("客户填写总金额", "客户总金额", "总金额"),
        "delivery_requirement": ("交货要求", "交期", "交货"),
        "surface_treatment": ("表面处理",),
    }

    def __init__(self) -> None:
        labels = sorted(
            {label for labels in self._label_groups.values() for label in labels} | {"备注"},
            key=len,
            reverse=True,
        )
        label_pattern = "|".join(re.escape(label) for label in labels)
        self._next_label = rf"(?=\s*(?:{label_pattern})\s*[：:]|$)"

    def extract(self, raw_text: str) -> QuoteData:
        values = {
            field: self._extract_label_value(raw_text, labels)
            for field, labels in self._label_groups.items()
        }

        specification = values["specification"]
        length, height = self._extract_dimensions(specification)

        surface_treatment = values["surface_treatment"]
        if surface_treatment is None:
            remark = self._extract_label_value(raw_text, ("备注",))
            if remark and re.search(r"喷涂|喷塑|镀锌|抛光|氧化|电镀|表面", remark):
                surface_treatment = remark

        return QuoteData(
            customer_name=values["customer_name"],
            product_name=values["product_name"],
            specification=specification,
            material=values["material"],
            length=length,
            height=height,
            quantity=self._extract_number(values["quantity"]),
            unit_price=self._extract_number(values["unit_price"]),
            customer_total_price=self._extract_number(values["customer_total_price"]),
            delivery_requirement=values["delivery_requirement"],
            surface_treatment=surface_treatment,
        )

    def _extract_label_value(self, text: str, labels: tuple[str, ...]) -> str | None:
        label_pattern = "|".join(re.escape(label) for label in sorted(labels, key=len, reverse=True))
        match = re.search(
            rf"(?:{label_pattern})\s*[：:]\s*(.*?)\s*{self._next_label}",
            text,
            flags=re.DOTALL,
        )
        if not match:
            return None
        value = match.group(1).strip(" \t\r\n，,；;")
        return value or None

    @staticmethod
    def _extract_number(value: str | None) -> Decimal | None:
        if value is None:
            return None
        match = re.search(r"(?<!\d)(\d+(?:\.\d+)?)(?!\d)", value.replace(",", ""))
        return Decimal(match.group(1)) if match else None

    @staticmethod
    def _extract_dimensions(specification: str | None) -> tuple[Decimal | None, Decimal | None]:
        if specification is None:
            return None, None
        match = re.search(
            r"(\d+(?:\.\d+)?)\s*(mm|cm|m)\s*[×xX*]\s*"
            r"(\d+(?:\.\d+)?)\s*(mm|cm|m)",
            specification,
            flags=re.IGNORECASE,
        )
        if not match:
            return None, None
        return (
            MockAIExtractor._to_millimetres(Decimal(match.group(1)), match.group(2)),
            MockAIExtractor._to_millimetres(Decimal(match.group(3)), match.group(4)),
        )

    @staticmethod
    def _to_millimetres(value: Decimal, unit: str) -> Decimal:
        factor = {"mm": Decimal("1"), "cm": Decimal("10"), "m": Decimal("1000")}
        return value * factor[unit.lower()]
